from flask import Flask, render_template, request, session, send_file
from fpdf import FPDF
import io
import os

app = Flask(__name__)
# Necessário para usar sessões (segurança dos dados temporários)
app.secret_key = 'sua_chave_secreta_aqui'

# 1. TELA INICIAL: Coleta dados básicos e decide o caminho
@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        # Salva os dados básicos na sessão temporária
        session['basico'] = {
            'nome': request.form['nome'],
            'cpf_cnpj': request.form['cpf_cnpj'],
            'tipo': request.form['tipo_empreendimento']
        }
        
        # Lógica de Desvio (Redirecionamento)
        tipo = request.form['tipo_empreendimento']
        
        if tipo == 'agro':
            return render_template('form_agro.html')
        elif tipo == 'industria':
            return render_template('form_industria.html')
            
    return render_template('index.html')

# 2. TELA FINAL: Coleta dados específicos e gera o PDF
@app.route('/finalizar', methods=['POST'])
def finalizar():
    # Recupera o que foi salvo na tela anterior
    dados_basicos = session.get('basico', {})
    
    # Pega os dados novos deste formulário específico
    dados_especificos = request.form.to_dict()
    
    # Junta tudo num dicionário só
    dados_completos = {**dados_basicos, **dados_especificos}
    
    # Gera o PDF (função interna)
    pdf_buffer = gerar_pdf_logic(dados_completos)
    
    # Salva o PDF na sessão ou retorna direto (aqui vamos retornar o download direto)
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name='licenciamento.pdf',
        mimetype='application/pdf'
    )

# Função auxiliar para gerar o PDF
def gerar_pdf_logic(dados):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    pdf.cell(200, 10, txt="Relatório de Caracterização", ln=True, align='C')
    pdf.ln(10)
    
    # Loop para escrever todos os dados
    for chave, valor in dados.items():
        # Formata a chave para ficar bonita
        chave_formatada = chave.replace('_', ' ').capitalize()
        # Forçamos o valor a ser string (str) para evitar erro com números
        pdf.cell(200, 10, txt=f"{chave_formatada}: {str(valor)}", ln=True)
        
    # --- AQUI ESTÁ A CORREÇÃO ---
    # 1. Pedimos o PDF como string (S) e codificamos para bytes (latin-1 é o padrão do FPDF)
    pdf_bytes = pdf.output(dest='S').encode('latin-1')
    
    # 2. Criamos o buffer com esses bytes
    buffer = io.BytesIO(pdf_bytes)
    
    # 3. Voltamos o ponteiro para o início do arquivo na memória
    buffer.seek(0)
    
    return buffer

if __name__ == '__main__':
    app.run(debug=True)