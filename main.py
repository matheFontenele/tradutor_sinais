# -*- coding: utf-8 -*-
import os
import unicodedata
from docx import Document
from docx.shared import Inches, Pt, RGBColor

def remover_acentos(texto):
    """Remove acentos e caracteres especiais do texto."""
    unicode_texto = unicodedata.normalize('NFKD', texto)
    return "".join([c for c in unicode_texto if not unicodedata.combining(c)])

def traduzir_para_datilologia(texto, pasta_imagens="sinais_png", arquivo_saida="traducao_libras.docx"):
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
                # Lista de caminhos possíveis para burlar o case-sensitive do Linux
                combinacoes = [
                    os.path.join(pasta_imagens, f"{letra.lower()}.png"),
                    os.path.join(pasta_imagens, f"{letra.lower()}.PNG"),
                    os.path.join(pasta_imagens, f"{letra.upper()}.png"),
                    os.path.join(pasta_imagens, f"{letra.upper()}.PNG")
                ]
                
                caminho_img = None
                for caminho in combinacoes:
                    if os.path.exists(caminho):
                        caminho_img = caminho
                        break
                
                if caminho_img:
                    run_img = p_sinais.add_run()
                    run_img.add_picture(caminho_img, width=Inches(0.6))
                    p_sinais.add_run(" ") 
                else:
                    # Exibe a letra em vermelho caso ela realmente não exista na pasta (como o T)
                    run_erro = p_sinais.add_run(f"[{letra.upper()}]")
                    run_erro.font.color.rgb = RGBColor(200, 0, 0)
                    p_sinais.add_run(" ")
        
        p_sinais.add_run("    |    ") 

    doc.save(arquivo_saida)
    print(f"\n🚀 Sucesso! Arquivo '{arquivo_saida}' gerado!")

if __name__ == "__main__":
    frase = input("Digite a frase que deseja traduzir para sinais: ")
    traduzir_para_datilologia(frase)