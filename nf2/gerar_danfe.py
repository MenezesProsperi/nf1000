#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Gerador de DANFE (Documento Auxiliar da Nota Fiscal Eletrônica)
Para teste da NF-e com CFOP 5118
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.platypus import Table, TableStyle
import xml.etree.ElementTree as ET
from datetime import datetime
import locale

# Configurar locale para português
try:
    locale.setlocale(locale.LC_ALL, 'pt_BR.UTF-8')
except:
    try:
        locale.setlocale(locale.LC_ALL, 'pt_BR')
    except:
        pass

def format_currency(value):
    """Formata valor como moeda brasileira"""
    try:
        return f"R$ {float(value):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except:
        return "R$ 0,00"

def format_cnpj(cnpj):
    """Formata CNPJ com pontuação"""
    if len(cnpj) == 14:
        return f"{cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:14]}"
    return cnpj

def format_cep(cep):
    """Formata CEP com hífen"""
    if len(cep) == 8:
        return f"{cep[:5]}-{cep[5:]}"
    return cep

def parse_xml(xml_file):
    """Parse do arquivo XML da NF-e"""
    tree = ET.parse(xml_file)
    root = tree.getroot()

    # Namespace do XML
    ns = {'nfe': 'http://www.portalfiscal.inf.br/nfe'}

    # Extrair dados principais
    data = {
        'numero': '4002',
        'serie': '1',
        'data_emissao': datetime.now().isoformat(),
        'nat_operacao': 'Venda à ordem',
        'tipo_ambiente': '2 - HOMOLOGAÇÃO',
        'emit_nome': '',
        'emit_cnpj': '',
        'emit_ie': '',
        'emit_endereco': '',
        'emit_bairro': '',
        'emit_cidade': '',
        'emit_cep': '',
        'dest_nome': '',
        'dest_cnpj': '',
        'dest_ie': '',
        'dest_endereco': '',
        'dest_bairro': '',
        'dest_cidade': '',
        'dest_cep': '',
        'produtos': [],
        'total_produtos': 0,
        'total_nf': 0,
        'info_complementar': '',
        'chave_acesso': '3524 0914 6748 2900 0184 5500 1000 0040 0211 9858 4544'
    }

    # Dados da NF-e - buscar sem namespace primeiro
    ide = root.find('.//ide')
    if ide is not None:
        data['numero'] = ide.find('.//nNF').text if ide.find('.//nNF') is not None else '4002'
        data['serie'] = ide.find('.//serie').text if ide.find('.//serie') is not None else '1'
        data['data_emissao'] = ide.find('.//dhEmi').text if ide.find('.//dhEmi') is not None else datetime.now().isoformat()
        data['nat_operacao'] = ide.find('.//natOp').text if ide.find('.//natOp') is not None else 'Venda à ordem'
        data['tipo_ambiente'] = '2 - HOMOLOGAÇÃO'  # Ambiente de teste

    # Dados do emitente
    emit = root.find('.//emit')
    if emit is not None:
        data['emit_nome'] = emit.find('.//xNome').text if emit.find('.//xNome') is not None else ''
        data['emit_cnpj'] = format_cnpj(emit.find('.//CNPJ').text if emit.find('.//CNPJ') is not None else '')
        data['emit_ie'] = emit.find('.//IE').text if emit.find('.//IE') is not None else ''
        ender_emit = emit.find('.//enderEmit')
        if ender_emit is not None:
            data['emit_endereco'] = f"{ender_emit.find('.//xLgr').text}, {ender_emit.find('.//nro').text}"
            data['emit_bairro'] = ender_emit.find('.//xBairro').text
            data['emit_cidade'] = f"{ender_emit.find('.//xMun').text}/{ender_emit.find('.//UF').text}"
            data['emit_cep'] = format_cep(ender_emit.find('.//CEP').text)

    # Dados do destinatário
    dest = root.find('.//dest')
    if dest is not None:
        data['dest_nome'] = dest.find('.//xNome').text if dest.find('.//xNome') is not None else ''
        data['dest_cnpj'] = format_cnpj(dest.find('.//CNPJ').text if dest.find('.//CNPJ') is not None else '')
        data['dest_ie'] = dest.find('.//IE').text if dest.find('.//IE') is not None else ''
        ender_dest = dest.find('.//enderDest')
        if ender_dest is not None:
            data['dest_endereco'] = f"{ender_dest.find('.//xLgr').text}, {ender_dest.find('.//nro').text}"
            if ender_dest.find('.//xCpl') is not None:
                data['dest_endereco'] += f" - {ender_dest.find('.//xCpl').text}"
            data['dest_bairro'] = ender_dest.find('.//xBairro').text
            data['dest_cidade'] = f"{ender_dest.find('.//xMun').text}/{ender_dest.find('.//UF').text}"
            data['dest_cep'] = format_cep(ender_dest.find('.//CEP').text)

    # Produtos
    produtos = []
    for item in root.findall('.//det'):
        prod = item.find('.//prod')
        if prod is not None:
            produto = {
                'codigo': prod.find('.//cProd').text,
                'descricao': prod.find('.//xProd').text,
                'ncm': prod.find('.//NCM').text,
                'cfop': prod.find('.//CFOP').text,
                'unidade': prod.find('.//uCom').text,
                'quantidade': float(prod.find('.//qCom').text),
                'valor_unitario': float(prod.find('.//vUnCom').text),
                'valor_total': float(prod.find('.//vProd').text)
            }

            # ICMS Simples Nacional
            icms = item.find('.//ICMSSN101')
            if icms is not None:
                produto['csosn'] = icms.find('.//CSOSN').text
                produto['credito_sn'] = float(icms.find('.//vCredICMSSN').text) if icms.find('.//vCredICMSSN') is not None else 0

            produtos.append(produto)
    data['produtos'] = produtos

    # Totais
    total = root.find('.//total/ICMSTot')
    if total is not None:
        data['total_produtos'] = float(total.find('.//vProd').text)
        data['total_nf'] = float(total.find('.//vNF').text)

    # Informações adicionais
    inf_adic = root.find('.//infAdic')
    if inf_adic and inf_adic.find('.//infCpl') is not None:
        data['info_complementar'] = inf_adic.find('.//infCpl').text

    return data

def gerar_danfe(xml_file, output_pdf):
    """Gera o PDF da DANFE"""

    # Parse do XML
    data = parse_xml(xml_file)

    # Criar PDF
    c = canvas.Canvas(output_pdf, pagesize=A4)
    width, height = A4

    # Cabeçalho
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, height - 40, "DANFE - DOCUMENTO AUXILIAR DA NOTA FISCAL ELETRÔNICA")

    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, height - 60, f"AMBIENTE: {data['tipo_ambiente']}")
    c.setFillColorRGB(1, 0, 0)  # Vermelho para homologação
    c.drawString(50, height - 75, "SEM VALOR FISCAL - NOTA DE TESTE")
    c.setFillColorRGB(0, 0, 0)  # Voltar para preto

    # Dados da empresa emitente
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, height - 100, data['emit_nome'])

    c.setFont("Helvetica", 10)
    c.drawString(50, height - 115, f"CNPJ: {data['emit_cnpj']}  -  IE: {data['emit_ie']}")
    c.drawString(50, height - 130, f"{data['emit_endereco']} - {data['emit_bairro']}")
    c.drawString(50, height - 145, f"{data['emit_cidade']} - CEP: {data['emit_cep']}")

    # Número e dados da NF
    c.setFont("Helvetica-Bold", 12)
    c.drawString(400, height - 100, f"NF-e Nº {data['numero']}")
    c.drawString(400, height - 115, f"Série: {data['serie']}")

    c.setFont("Helvetica", 10)
    data_formatada = datetime.fromisoformat(data['data_emissao'].replace('T', ' ').split('-03:00')[0])
    c.drawString(400, height - 130, f"Data: {data_formatada.strftime('%d/%m/%Y %H:%M')}")

    # Natureza da operação
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, height - 170, f"Natureza da Operação: {data['nat_operacao']}")

    # Linha separadora
    c.line(50, height - 180, width - 50, height - 180)

    # Dados do destinatário
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, height - 200, "DESTINATÁRIO/REMETENTE:")

    c.setFont("Helvetica", 10)
    c.drawString(50, height - 215, f"Nome: {data['dest_nome']}")
    c.drawString(50, height - 230, f"CNPJ: {data['dest_cnpj']}  -  IE: {data['dest_ie']}")
    c.drawString(50, height - 245, f"Endereço: {data['dest_endereco']} - {data['dest_bairro']}")
    c.drawString(50, height - 260, f"Cidade: {data['dest_cidade']} - CEP: {data['dest_cep']}")

    # Linha separadora
    c.line(50, height - 270, width - 50, height - 270)

    # Produtos
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, height - 290, "DADOS DO PRODUTO/SERVIÇO:")

    # Cabeçalho da tabela
    y_pos = height - 310
    c.setFont("Helvetica-Bold", 8)
    c.drawString(50, y_pos, "Código")
    c.drawString(100, y_pos, "Descrição")
    c.drawString(280, y_pos, "NCM")
    c.drawString(330, y_pos, "CFOP")
    c.drawString(370, y_pos, "UN")
    c.drawString(400, y_pos, "Qtde")
    c.drawString(440, y_pos, "V.Unit")
    c.drawString(500, y_pos, "V.Total")

    # Linha do cabeçalho
    y_pos -= 5
    c.line(50, y_pos, width - 50, y_pos)

    # Itens
    c.setFont("Helvetica", 8)
    for produto in data['produtos']:
        y_pos -= 15
        c.drawString(50, y_pos, produto['codigo'][:10])
        c.drawString(100, y_pos, produto['descricao'][:30])
        c.drawString(280, y_pos, produto['ncm'])
        c.drawString(330, y_pos, produto['cfop'])
        c.drawString(370, y_pos, produto['unidade'])
        c.drawString(400, y_pos, f"{produto['quantidade']:.2f}")
        c.drawString(440, y_pos, f"{produto['valor_unitario']:.2f}")
        c.drawString(500, y_pos, f"{produto['valor_total']:.2f}")

    # Linha após produtos
    y_pos -= 10
    c.line(50, y_pos, width - 50, y_pos)

    # Totais
    y_pos -= 20
    c.setFont("Helvetica-Bold", 10)
    c.drawString(350, y_pos, "VALOR TOTAL DOS PRODUTOS:")
    c.drawString(480, y_pos, format_currency(data['total_produtos']))

    y_pos -= 20
    c.setFont("Helvetica-Bold", 12)
    c.drawString(350, y_pos, "VALOR TOTAL DA NOTA:")
    c.drawString(480, y_pos, format_currency(data['total_nf']))

    # Informações adicionais
    y_pos -= 40
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y_pos, "INFORMAÇÕES COMPLEMENTARES:")

    y_pos -= 15
    c.setFont("Helvetica", 8)

    # Quebrar texto das informações complementares
    if 'info_complementar' in data:
        lines = data['info_complementar'].split('\n')
        for line in lines:
            if y_pos < 100:  # Evitar escrever muito baixo na página
                break
            c.drawString(50, y_pos, line[:100])  # Limitar largura da linha
            y_pos -= 12

    # Chave de acesso
    c.setFont("Helvetica-Bold", 9)
    c.drawString(50, 50, "CHAVE DE ACESSO:")
    c.setFont("Helvetica", 9)
    c.drawString(150, 50, data['chave_acesso'])

    # Rodapé
    c.setFont("Helvetica", 8)
    c.drawString(50, 30, f"DANFE gerada em {datetime.now().strftime('%d/%m/%Y %H:%M:%S')} - Ambiente de Homologação")

    # Salvar PDF
    c.save()

    return output_pdf

if __name__ == "__main__":
    xml_file = "/home/andre/Desktop/projetos/nf (BACKUP COM COMMIT)/NF_VENDA_5118_TESTE.xml"
    output_pdf = "/home/andre/Desktop/projetos/nf (BACKUP COM COMMIT)/DANFE_TESTE_5118.pdf"

    try:
        pdf_gerado = gerar_danfe(xml_file, output_pdf)
        print(f"DANFE gerada com sucesso: {pdf_gerado}")
    except Exception as e:
        print(f"Erro ao gerar DANFE: {str(e)}")
        import traceback
        traceback.print_exc()