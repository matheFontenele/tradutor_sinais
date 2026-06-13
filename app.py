# -*- coding: utf-8 -*-
import os
import unicodedata
import io
import base64
import streamlit as st
from docx import Document
from docx.shared import Inches, RGBColor
from fpdf import FPDF  # Nova biblioteca para geração de PDF

# Configuração da página
st.set_page_config(page_title="Tradutor: Linguagem de Sinais", layout="centered")

# CSS customizado com a correção das imagens e sua paleta de cores
st.markdown("""
<style>
/* Fundo geral */
.stApp {
    background-color: #D2B48C; /* Tan - marrom claro */
    color: #000000;
}

/* Área principal */
.main { background-color: #D2B48C; color: #000000; }
h1, h2, h3, h4, h5, h6 { color: #000000 !important; }
p, label, span, div { color: #000000; }

/* Campo de texto */
.stTextInput input {
    background-color: #F5E6D3;
    color: #000000;
    border: 1px solid #8B7355;
    border-radius: 8px;
}
.stTextInput input::placeholder { color: #5C4033; }

/* Container da palavra */
.palavra-container {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    padding: 15px;
    background: #F5E6D3;
    border-radius: 12px;
    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    margin-bottom: 15px;
    align-items: center;
}

/* Cards das letras */
.letra-card {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    border: 1px solid #C19A6B;
    border-radius: 8px;
    padding: 6px;
    background: #FFF8F0;
    width: 65px;
    height: 75px;
    transition: transform 0.2s;
}
.letra-card:hover { transform: translateY(-2px); }

/* Correção das imagens */
.letra-card img {
    width: 100%;
    height: 100%;
    object-fit: contain;
    border-radius: 4px;
}

/* Erros */
.letra-erro {
    color: #B22222;
    font-weight: bold;
    font-size: 20px;
    padding: 10px;
    border: 2px dashed #CD5C5C;
    border-radius: 8px;
    background: #FFE4E1;
    width: 65px;
    text-align: center;
}

/* Botão Gerar e Download */
.stButton button, .stDownloadButton button {
    background-color: #8B5A2B !important;
    color: white !important;
    border-radius: 8px;
    border: none;
    font-weight: bold;
    width: 100%;
}
.stButton button:hover, .stDownloadButton button:hover {
    background-color: #6F4518 !important;
    color: white !important;
}
</style>
""", unsafe_allow_html=True)

def remover_acentos(texto):
    unicode_texto = unicodedata.normalize('NFKD', texto)
    return "".join([c for c in unicode_texto if not unicodedata.combining(c)])

def img_to_base64(caminho_img):
    with open(caminho_img, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode()

# --- GERADOR WORD ---
def gerar_documento_word(texto, pasta_imagens="sinais_png"):
    doc = Document()
    doc.add_heading("Traducao em Alfabeto Manual", level=1)
    
    p_origem = doc.add_paragraph()
    p_origem.add_run("Texto Original: ").bold = True
    p_origem.add_run(texto)
    
    doc.add_heading("Resultado em Sinais:", level=2)
    p_sinais = doc.add_paragraph()
    
    texto_limpo = remover_acentos(texto.lower())
    palavras = texto_limpo.split()
    
    for idx, palavra in enumerate(palavras):
        for char in palavra:
            if char.isalnum():
                combinacoes = [
                    os.path.join(pasta_imagens, f"{char.lower()}.png"),
                    os.path.join(pasta_imagens, f"{char.lower()}.PNG"),
                    os.path.join(pasta_imagens, f"{char.upper()}.png"),
                    os.path.join(pasta_imagens, f"{char.upper()}.PNG")
                ]
                caminho_img = next((c for c in combinacoes if os.path.exists(c)), None)
                
                if caminho_img:
                    run_img = p_sinais.add_run()
                    run_img.add_picture(caminho_img, width=Inches(0.6))
                    p_sinais.add_run(" ") 
                else:
                    run_erro = p_sinais.add_run(f"[{char.upper()}]")
                    run_erro.font.color.rgb = RGBColor(200, 0, 0)
                    p_sinais.add_run(" ")
                    
        # Adiciona o hífen de divisão apenas entre as palavras
        if idx < len(palavras) - 1:
            p_sinais.add_run(" - ") 
    
    conteudo_ficheiro = io.BytesIO()
    doc.save(conteudo_ficheiro)
    conteudo_ficheiro.seek(0)
    return conteudo_ficheiro

# --- GERADOR PDF ---
def gerar_documento_pdf(texto, pasta_imagens="sinais_png"):
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_margins(15, 15, 15)
    pdf.add_page()
    
    # Cabeçalhos estruturados
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "Traducao em Alfabeto Manual", ln=True)
    pdf.ln(4)
    
    pdf.set_font("Helvetica", "", 12)
    pdf.write(6, "Texto Original: ")
    pdf.set_font("Helvetica", "B", 12)
    pdf.write(6, f"{texto}\n")
    pdf.ln(6)
    
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "Resultado em Sinais:", ln=True)
    pdf.ln(4)
    
    texto_limpo = remover_acentos(texto.lower())
    palavras = texto_limpo.split()
    
    # Configurações de posicionamento das imagens no PDF
    x_inicial = 15
    largura_maxima = 210 - 15  # Limite da margem direita (A4 tem 210mm)
    img_w, img_h = 12, 15      # Tamanho de cada letra em milímetros
    espaco_letras = 2
    espaco_hifen = 8
    
    x = x_inicial
    y = pdf.get_y()
    
    for idx, palavra in enumerate(palavras):
        chars_validos = [c for c in palavra if c.isalnum()]
        if not chars_validos:
            continue
            
        # Calcula a largura total que a palavra vai ocupar
        largura_palavra = len(chars_validos) * (img_w + espaco_letras) - espaco_letras
        
        # Se a palavra estourar a linha, quebra para a próxima
        if x + largura_palavra > largura_maxima:
            x = x_inicial
            y += img_h + 5
            if y + img_h > 275:  # Evita estourar o fim da página
                pdf.add_page()
                y = 15
                
        for char in chars_validos:
            combinacoes = [
                os.path.join(pasta_imagens, f"{char.lower()}.png"),
                os.path.join(pasta_imagens, f"{char.lower()}.PNG"),
                os.path.join(pasta_imagens, f"{char.upper()}.png"),
                os.path.join(pasta_imagens, f"{char.upper()}.PNG")
            ]
            caminho_img = next((c for c in combinacoes if os.path.exists(c)), None)
            
            if caminho_img:
                pdf.image(caminho_img, x=x, y=y, w=img_w, h=img_h)
            else:
                # Trata caracteres não encontrados
                pdf.set_xy(x, y + (img_h/2) - 3)
                pdf.set_font("Helvetica", "B", 10)
                pdf.set_text_color(200, 0, 0)
                pdf.cell(img_w, 6, f"[{char.upper()}]", align="C")
                pdf.set_text_color(0, 0, 0)
                
            x += img_w + espaco_letras
            
        # Adiciona o hífen entre as palavras
        if idx < len(palavras) - 1:
            if x + espaco_hifen > largura_maxima:
                x = x_inicial
                y += img_h + 5
                if y + img_h > 275:
                    pdf.add_page()
                    y = 15
                    
            pdf.set_xy(x, y + (img_h/2) - 3)
            pdf.set_font("Helvetica", "B", 12)
            pdf.cell(espaco_hifen, 6, "-", align="C")
            x += espaco_hifen

    # Retorna o arquivo como bytes estruturados
    pdf_bytes = pdf.output()
    return io.BytesIO(pdf_bytes)

# --- INTERFACE GRÁFICA ---

st.title("Tradutor linguagem de sinais - Datilologia")
st.caption("Transforme textos em alfabeto manual e gere relatórios em Word e PDF instantaneamente.")

frase_utilizador = st.text_input("O que você deseja traduzir?", placeholder="Digite uma frase ou palavra aqui...")

# Botão para disparar a tradução
if st.button("Gerar Tradução"):
    if frase_utilizador:
        st.subheader("Visualização dos Sinais")
        
        texto_limpo = remover_acentos(frase_utilizador.lower())
        palavras = texto_limpo.split()
        
        html_resultado = '<div style="display: flex; flex-direction: column; gap: 10px;">'
        
        for palavra in palavras:
            chars_validos = [c for c in palavra if c.isalnum()]
            if not chars_validos:
                continue
                
            html_resultado += '<div class="palavra-container">'
            
            for char in chars_validos:
                combinacoes = [
                    os.path.join("sinais_png", f"{char.lower()}.png"),
                    os.path.join("sinais_png", f"{char.upper()}.png")
                ]
                caminho_img = next((c for c in combinacoes if os.path.exists(c)), None)
                
                if caminho_img:
                    b64_str = img_to_base64(caminho_img)
                    html_resultado += f'<div class="letra-card"><img src="data:image/png;base64,{b64_str}"/></div>'
                else:
                    html_resultado += f'<div class="letra-erro">[{char.upper()}]</div>'
                    
            html_resultado += '</div>'
            
        html_resultado += '</div>'
        st.markdown(html_resultado, unsafe_allow_html=True)
        
        st.divider()
        
        # Geração paralela dos documentos em memória
        with st.spinner("Preparando os arquivos para download..."):
            ficheiro_word = gerar_documento_word(frase_utilizador)
            ficheiro_pdf = gerar_documento_pdf(frase_utilizador)
        
        # Organização visual dos botões lado a lado
        col1, col2 = st.columns(2)
        
        with col1:
            st.download_button(
                label="📥 Baixar em Word (.docx)",
                data=ficheiro_word,
                file_name="traducao_libras.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True
            )
            
        with col2:
            st.download_button(
                label="📄 Baixar em PDF (.pdf)",
                data=ficheiro_pdf,
                file_name="traducao_libras.pdf",
                mime="application/pdf",
                use_container_width=True
            )
    else:
        st.warning("Por favor, digite alguma frase antes de clicar em Gerar.")