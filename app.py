# -*- coding: utf-8 -*-
import os
import unicodedata
import io
import base64
import streamlit as st
from docx import Document
from docx.shared import Inches, RGBColor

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
    height: 75px; /* Altura fixa para manter o alinhamento */
    transition: transform 0.2s;
}
.letra-card:hover { transform: translateY(-2px); }

/* CORREÇÃO DAS IMAGENS GIGANTES */
.letra-card img {
    width: 100%;
    height: 100%;
    object-fit: contain; /* Garante que a imagem não estoure o card */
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

def gerar_documento_word(texto, pasta_imagens="sinais_png"):
    doc = Document()
    doc.add_heading("Tradução em Alfabeto Manual", level=1)
    
    p_origem = doc.add_paragraph()
    p_origem.add_run("Texto Original: ").bold = True
    p_origem.add_run(texto)
    
    doc.add_heading("Resultado em Sinais:", level=2)
    p_sinais = doc.add_paragraph()
    
    texto_limpo = remover_acentos(texto.lower())
    palavras = texto_limpo.split()
    
    for palavra in palavras:
        for char in palavra:
            if char.isalnum(): # Aceita letras e números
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
        p_sinais.add_run("    --    ") 
    
    conteudo_ficheiro = io.BytesIO()
    doc.save(conteudo_ficheiro)
    conteudo_ficheiro.seek(0)
    return conteudo_ficheiro

# --- INTERFACE GRÁFICA ---

st.title("Tradutor linguagem de sinais - Datilologia")
st.caption("Transforme textos em alfabeto manual e gere relatórios em Word instantaneamente.")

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
        
        with st.spinner("Preparando o documento Word..."):
            ficheiro_word = gerar_documento_word(frase_utilizador)
        
        st.download_button(
            label="📥 Baixar Documento Word (.docx)",
            data=ficheiro_word,
            file_name="traducao_libras.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            use_container_width=True
        )
    else:
        st.warning("Por favor, digite alguma frase antes de clicar em Gerar.")