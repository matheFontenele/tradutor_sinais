# -*- coding: utf-8 -*-
import os
import unicodedata
import io
import base64
import streamlit as st
from docx import Document
from docx.shared import Inches, RGBColor

# Configuração da página
st.set_page_config(page_title="Tradutor de Libras", page_icon="🤟", layout="centered")

# CSS customizado para deixar a interface moderna
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stTextInput { margin-bottom: 20px; }
    
    /* Container da palavra em Libras */
    .palavra-container {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        padding: 15px;
        background: white;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        margin-bottom: 15px;
        align-items: center;
    }
    
    /* Card de cada letra */
    .letra-card {
        display: flex;
        flex-direction: column;
        align-items: center;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 6px;
        background: #f8fafc;
        width: 65px;
        transition: transform 0.2s;
    }
    .letra-card:hover { transform: translateY(-2px); }
    .letra-card img { width: 100%; height: auto; border-radius: 4px; }
    
    /* Indicador de erro (letra faltando) */
    .letra-erro {
        color: #ef4444;
        font-weight: bold;
        font-size: 20px;
        padding: 10px;
        border: 2px dashed #fca5a5;
        border-radius: 8px;
        background: #fef2f2;
    }
    
    /* Separador de palavras */
    .separador {
        font-size: 24px;
        color: #94a3b8;
        font-weight: bold;
        margin: 0 10px;
    }
    </style>
""", unsafe_allow_html=True)

def remover_acentos(texto):
    unicode_texto = unicodedata.normalize('NFKD', texto)
    return "".join([c for c in unicode_texto if not unicodedata.combining(c)])

def img_to_base64(caminho_img):
    """Converte a imagem para base64 para renderizar direto no HTML do Streamlit."""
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
        for letra in palavra:
            if letra.isalpha():
                combinacoes = [
                    os.path.join(pasta_imagens, f"{letra.lower()}.png"),
                    os.path.join(pasta_imagens, f"{letra.lower()}.PNG"),
                    os.path.join(pasta_imagens, f"{letra.upper()}.png"),
                    os.path.join(pasta_imagens, f"{letra.upper()}.PNG")
                ]
                caminho_img = next((c for c in combinacoes if os.path.exists(c)), None)
                
                if caminho_img:
                    run_img = p_sinais.add_run()
                    run_img.add_picture(caminho_img, width=Inches(0.6))
                    p_sinais.add_run(" ") 
                else:
                    run_erro = p_sinais.add_run(f"[{letra.upper()}]")
                    run_erro.font.color.rgb = RGBColor(200, 0, 0)
                    p_sinais.add_run(" ")
        p_sinais.add_run("    |    ") 
    
    conteudo_ficheiro = io.BytesIO()
    doc.save(conteudo_ficheiro)
    conteudo_ficheiro.seek(0)
    return conteudo_ficheiro

# --- INTERFACE GRÁFICA ---

st.title("🤟 Tradutor de Libras - Datilologia")
st.caption("Transforme textos em alfabeto manual e gere relatórios em Word instantaneamente.")

frase_utilizador = st.text_input("O que você deseja traduzir?", placeholder="Digite uma frase ou palavra aqui...")

if frase_utilizador:
    st.subheader("Visualização dos Sinais")
    
    texto_limpo = remover_acentos(frase_utilizador.lower())
    palavras = texto_limpo.split()
    
    # Container geral que agrupa as palavras na tela
    html_resultado = '<div style="display: flex; flex-direction: column; gap: 10px;">'
    
    for idx, palavra in enumerate(palavras):
        letras_validas = [l for l in palavra if l.isalpha()]
        if not letras_validas:
            continue
            
        html_resultado += '<div class="palavra-container">'
        
        for letra in letras_validas:
            combinacoes = [
                os.path.join("sinais_png", f"{letra.lower()}.png"),
                os.path.join("sinais_png", f"{letra.upper()}.png")
            ]
            caminho_img = next((c for c in combinacoes if os.path.exists(c)), None)
            
            if caminho_img:
                b64_str = img_to_base64(caminho_img)
                html_resultado += f'<div class="letra-card"><img src="data:image/png;base64,{b64_str}"/></div>'
            else:
                html_resultado += f'<div class="letra-erro">[{letra.upper()}]</div>'
                
        html_resultado += '</div>'
        
    html_resultado += '</div>'
    st.markdown(html_resultado, unsafe_allow_html=True)
    
    st.divider()
    
    # Área de Download lateral ou inferior bem acabada
    with st.spinner("Preparando o documento Word..."):
        ficheiro_word = gerar_documento_word(frase_utilizador)
    
    st.download_button(
        label="📥 Baixar Documento Word (.docx)",
        data=ficheiro_word,
        file_name="traducao_libras.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        use_container_width=True
    )