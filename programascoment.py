import sys
from dataclasses import dataclass

ordem = 5
NULO = -1

tamcab = 4
nintspag = 1 + (ordem - 1) + (ordem - 1) + ordem
tampag = nintspag * 4


class Pagina:
    def __init__(self):
        self.numChaves = 0
        self.chaves = [NULO] * (ordem - 1)
        self.offsets = [NULO] * (ordem - 1)
        self.filhos = [NULO] * ordem

def leint4(arq):
    dados = arq.read(4)
    if len(dados) < 4:
        raise ValueError("erro ao ler inteiro")

    return int.from_bytes(dados, byteorder='little', signed=True)


def escreveint4(arq, valor):
     arq.write(valor.to_bytes(4, 'little', signed=True))


def leint2(arq):
    dados = arq.read(2)
    if len(dados) < 2:
        raise ValueError("erro ao ler tamanho")
    
    return int.from_bytes(dados, 'little')


def escreveint2(arq, valor):
    arq.write(valor.to_bytes(2, 'little'))


def lepag(arqarvb, rrn):
    pos = tamcab + rrn * tampag
    arqarvb.seek(pos)

    pag = Pagina()
    pag.numChaves = leint4(arqarvb)

    i = 0
    while i < ordem - 1:
        pag.chaves[i] = leint4(arqarvb)
        i = i + 1

    i = 0
    while i < ordem - 1:
        pag.offsets[i] = leint4(arqarvb)
        i = i + 1

    i = 0
    while i < ordem:
        pag.filhos[i] = leint4(arqarvb)
        i = i + 1

    return pag


def escrevepag(arqarvb, rrn, pag):
    pos = tamcab + rrn * tampag
    arqarvb.seek(pos)

    escreveint4(arqarvb, pag.numChaves)

    i = 0
    while i < ordem - 1:
        escreveint4(arqarvb, pag.chaves[i])
        i = i + 1

    i = 0
    while i < ordem - 1:
        escreveint4(arqarvb, pag.offsets[i])
        i = i + 1

    i = 0
    while i < ordem:
        escreveint4(arqarvb, pag.filhos[i])
        i = i + 1


def novoRRN(arqarvb):
    arqarvb.seek(0, 2)
    fim = arqarvb.tell()
    return (fim - tamcab) // tampag

def leraiz(arqarvb):
    arqarvb.seek(0)
    return leint4(arqarvb)

def salvaraiz(arqarvb, raiz):
    arqarvb.seek(0)
    escreveint4(arqarvb, raiz)

def buscanapag(chave, pag):
    pos = 0
    while pos < pag.numChaves and chave > pag.chaves[pos]:
        pos = pos + 1

    if pos < pag.numChaves and chave == pag.chaves[pos]:
        return [True, pos]

    return [False, pos]


def buscanarvore(arqarvb, chave, rrn):
    if rrn == NULO:
        return [False, NULO, NULO]

    pag = lepag(arqarvb, rrn)
    resultadobusca = buscanapag(chave, pag)
    achou = resultadobusca[0]
    pos = resultadobusca[1]

    if achou:
        return [True, rrn, pos]

    return buscanarvore(arqarvb, chave, pag.filhos[pos])


def inserechavepromo(chave, offset, filhoD, pag):
    i = pag.numChaves
    while i > 0 and chave < pag.chaves[i - 1]:
        pag.chaves[i] = pag.chaves[i - 1]
        pag.offsets[i] = pag.offsets[i - 1]
        pag.filhos[i + 1] = pag.filhos[i]
        i = i - 1

    pag.chaves[i] = chave
    pag.offsets[i] = offset
    pag.filhos[i + 1] = filhoD
    pag.numChaves = pag.numChaves + 1


def divide(arqarvb, chavePro, offsetPro, filhoDpro, pag):
    chavtempo = list(pag.chaves)
    chavtempo.append(NULO)
    ofssettempo = list(pag.offsets)
    ofssettempo.append(NULO)
    filhitemp = list(pag.filhos)
    filhitemp.append(NULO)

    i = pag.numChaves
    while i > 0 and chavePro < chavtempo[i - 1]:
        chavtempo[i] = chavtempo[i - 1]
        ofssettempo[i] = ofssettempo[i - 1]
        filhitemp[i + 1] = filhitemp[i]
        i = i - 1

    chavtempo[i] = chavePro
    ofssettempo[i] = offsetPro
    filhitemp[i + 1] = filhoDpro

    meio = ordem // 2
    chaveMeio = chavtempo[meio]
    offsetMeio = ofssettempo[meio]

    noesq = meio
    pag.chaves = chavtempo[:noesq] + [NULO] * (ordem - 1 - noesq)
    pag.offsets = ofssettempo[:noesq] + [NULO] * (ordem - 1 - noesq)
    pag.filhos = filhitemp[:noesq + 1] + [NULO] * (ordem - noesq - 1)
    pag.numChaves = noesq

    novaPag = Pagina()
    nodir = ordem - 1 - meio
    novaPag.chaves[:nodir] = chavtempo[meio + 1: meio + 1 + nodir]
    novaPag.offsets[:nodir] = ofssettempo[meio + 1: meio + 1 + nodir]
    novaPag.filhos[:nodir + 1] = filhitemp[meio + 1: meio + 1 + nodir + 1]
    novaPag.numChaves = nodir

    rrnNovaPag = novoRRN(arqarvb)

    return [chaveMeio, offsetMeio, rrnNovaPag, pag, novaPag]


def inserechave(arqarvb, chave, offset, rrnatual):
    if rrnatual == NULO:
        return [chave, offset, NULO, True]

    pag = lepag(arqarvb, rrnatual)

    resultadobusca = buscanapag(chave, pag)
    achou = resultadobusca[0]
    pos = resultadobusca[1]

    if achou:
        raise ValueError('Chave duplicada: ' + str(chave))

    resultadofilho = inserechave(arqarvb, chave, offset, pag.filhos[pos])
    chavePro = resultadofilho[0]
    offsetPro = resultadofilho[1]
    filhoDpro = resultadofilho[2]
    promo = resultadofilho[3]

    if not promo:
        return [NULO, NULO, NULO, False]

    if pag.numChaves < ordem - 1:
        
        inserechavepromo(chavePro, offsetPro, filhoDpro, pag)
        escrevepag(arqarvb, rrnatual, pag)
        return [NULO, NULO, NULO, False]
    
    else:
        resultadodivisao = divide(arqarvb, chavePro, offsetPro, filhoDpro, pag)
        chaveMeio = resultadodivisao[0]
        offsetMeio = resultadodivisao[1]
        rrnNovaPag = resultadodivisao[2]
        pag = resultadodivisao[3]
        novaPag = resultadodivisao[4]

        escrevepag(arqarvb, rrnatual, pag)
        escrevepag(arqarvb, rrnNovaPag, novaPag)

        return [chaveMeio, offsetMeio, rrnNovaPag, True]

def inserenarvore(arqarvb, chave, offset, raiz):

    resultadoinsercao = inserechave(arqarvb, chave, offset, raiz)
    chavePro = resultadoinsercao[0]
    offsetPro = resultadoinsercao[1]
    filhoDpro = resultadoinsercao[2]
    promo = resultadoinsercao[3]

    if promo:
        pNova = Pagina()
        pNova.chaves[0] = chavePro
        pNova.offsets[0] = offsetPro
        pNova.filhos[0] = raiz
        pNova.filhos[1] = filhoDpro
        pNova.numChaves = 1

        novoRrn = novoRRN(arqarvb)
        escrevepag(arqarvb, novoRrn, pNova)
        raiz = novoRrn

    return raiz

def leregistro(arqgames, offset):
    
    arqgames.seek(offset)
    tamanho = leint2(arqgames)

    dadosbby = arqgames.read(tamanho)

    dados = dadosbby.decode('utf-8')
    campos = dados.rstrip('|').split('|')

    chave = int(campos[0])
    nome = campos[1]
    ano = campos[2]
    genero = campos[3]
    criadora = campos[4]
    plataforma = campos[5]

    return chave, nome, ano, genero,criadora, plataforma, tamanho

def escreveregistro(arqgames, linharegistro):
    arqgames.seek(0, 2)
    novooff = arqgames.tell()

    dados = linharegistro.strip()
    if dados[len(dados) - 1] != '|':
        dados = dados + '|'

    dadosbby = dados.encode('utf-8')
    tamanho = len(dadosbby)

    escreveint2(arqgames, tamanho)
    arqgames.write(dadosbby)
    
    return novooff, tamanho

def criaindice(nomearqgames, nomearqvb):
    
    arqgames = open(nomearqgames, 'rb')
    arqarvb = open(nomearqvb, 'w+b')

    try:
        raiz = NULO
        escreveint4(arqarvb, raiz)

        arqgames.seek(0, 2)
        tam_games = arqgames.tell()
        arqgames.seek(0)
        offatual = 0

        while offatual < tam_games:
            chave, nome, ano, genero,   criadora, plataforma, tamanho = leregistro(arqgames, offatual)
            raiz = inserenarvore(arqarvb, chave, offatual, raiz)
            offatual = offatual + 2 + tamanho

        salvaraiz(arqarvb, raiz)
        print('Árvore-B criada com sucesso!')

    except Exception as e:
        print('erro durante a criação do índice: ' + str(e))

        arqgames.close()
        arqarvb.close()

def buscaregistro(arqarvb, chave, raiz, arqgames):
    print('busca pela chave ' + str(chave))

    resultadobusca = buscanarvore(arqarvb, chave, raiz)
    achou = resultadobusca[0]
    rrn_encontrado = resultadobusca[1]
    pos = resultadobusca[2]

    if achou:
        pag = lepag(arqarvb, rrn_encontrado)
        offset = pag.offsets[pos]

        c, nome, ano, genero,   criadora, plataforma, tamanho = leregistro(arqgames, offset)
        dados = str(c) + '|' + nome + '|' + ano + '|' + genero + '|' +  criadora + '|' + plataforma + '|'
        print(dados + ' (' + str(tamanho) + ' bytes - offset ' + str(offset) + ')')
    else:
        print('Erro: chave ' + str(chave) + ' não encontrada')

def insereregistro(arqarvb, linharegistro, raiz, arqgames):
    campos = linharegistro.strip().split('|')
    chave = int(campos[0])

    print('inserção do registro: ' + str(chave) )

    resultadobusca = buscanarvore(arqarvb, chave, raiz)
    achou = resultadobusca[0]
    rrn_encontrado = resultadobusca[1]
    pos_encontrada = resultadobusca[2]

    if achou:
        print('Erro: chave ' + str(chave) + ' duplicada')
        return raiz

    novooff, tamanho = escreveregistro(arqgames, linharegistro)

    raiz = inserenarvore(arqarvb, chave, novooff, raiz)

    c, nome, ano, genero,   criadora, plataforma, tamanho = leregistro(arqgames, novooff)
    dados = str(c) + '|' + nome + '|' + ano + '|' + genero + '|' +  criadora + '|' + plataforma + '|'
    print(dados + ' (' + str(tamanho) + ' bytes - offset ' + str(novooff) + ')')

    return raiz

def operacoes(operacao, nomearqgames, nomearqvb):

    arqarvb = open(nomearqvb, 'r+b')
    arqgames = open(nomearqgames, 'r+b')
    arqdeop = open(operacao, 'r', encoding='utf-8')
   
    try:
        raiz = leraiz(arqarvb)

        for linha in arqdeop:
            linha = linha.strip()
            if not linha:
                continue

            tipo = linha[0]
            argumento = linha[2:].strip()

            if tipo == 'b':
                chave = int(argumento)
                buscaregistro(arqarvb, chave, raiz, arqgames)

            elif tipo == 'i':
                raiz = insereregistro(arqarvb, argumento, raiz, arqgames)


        salvaraiz(arqarvb, raiz)
        print('As operações do arquivo' + operacao + ' foram concluídas !')

    finally:
        arqdeop.close()
        arqgames.close()
        arqarvb.close()

def printarvore(nomearqvb):
    
    arqarvb = open(nomearqvb, 'rb')
    raiz = leraiz(arqarvb)

    arqarvb.seek(0, 2)
    tamarq = arqarvb.tell()
    numpags = (tamarq - tamcab) // tampag

    rrn = 0
    while rrn < numpags:
        pag = lepag(arqarvb, rrn)

        chavestr = ''
        i = 0
        while i < len(pag.chaves):
            chavestr = chavestr + str(pag.chaves[i])
            if i < len(pag.chaves) - 1:
                chavestr = chavestr + ' | '
            i = i + 1

        ofsetstr = ''
        i = 0
        while i < len(pag.offsets):
            ofsetstr = ofsetstr + str(pag.offsets[i])
            if i < len(pag.offsets) - 1:
                ofsetstr = ofsetstr + ' | '
            i = i + 1

        filhostr = ''
        i = 0
        while i < len(pag.filhos):
            filhostr = filhostr + str(pag.filhos[i])
            if i < len(pag.filhos) - 1:
                filhostr = filhostr + ' | '
            i = i + 1

        print('página ' + str(rrn) + ':')
        print('chaves = ' + chavestr)
        print('offsets = ' + ofsetstr)
        print('filhos = ' + filhostr)

        if rrn == raiz:
            print('- - Raiz - -')
        else:
            print('- - - - - - ')

        print()
        rrn = rrn + 1

    arqarvb.close()

def main():
    if len(sys.argv) < 2:
        sys.exit(1)

    flag = sys.argv[1]

    if flag == '-b':
        criaindice('games.dat', 'btree.dat')

    elif flag == '-e':
        if len(sys.argv) < 3:
            sys.exit(1)
        operacoes(sys.argv[2], 'games.dat', 'btree.dat')

    elif flag == '-p':
        printarvore('btree.dat')

if __name__ == '__main__':
    main()
