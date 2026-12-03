"""Conteúdo completo da Lição 1 («Como é a pessoa?») — SC1 APOIO Unidade 2.

Segue a estrutura de 5 momentos:
1. Pista 1 (motivação pelo caso)
2. Ensinar (1 ideia por ecrã, texto grande, tocar para revelar, apoio opcional em chinês de Macau)
3. Ficha (5 exercícios variados numerados 1..5 = ecrã e papel, incluindo a tarefa especial «Desenhar o rosto»)
4. Eliminar suspeitos no quadro (12 -> 8)
5. Gancho para a Lição 2 (roupa e cores)
"""
from __future__ import annotations

from typing import Dict, List


SLIDES_ENSINAR: List[Dict[str, object]] = [
    {
        "id": "L1-S1",
        "ordem": 1,
        "tipo": "abertura_pista",
        "titulo_pt": "O caso da mochila · Pista 1",
        "titulo_zh": "書包誤拿事件 · 線索 1",
        "fala_guia_pt": "Alguém levou a mochila da Mei por engano! Lê a Pista 1. Que palavras precisamos hoje?",
        "fala_guia_zh": "有人不小心錯拿了 Mei 的書包！讀讀線索 1，今天我們需要先學會哪些葡文詞語？",
        "destaque_pt": "«A pessoa é nova e alta. Tem o cabelo escuro e não tem barba nem bigode.»",
        "destaque_zh": "「這個人年輕、身材高。他／她有一頭深色頭髮，沒有鬍鬚也沒有八字鬚。」",
        "cartoes_revelar": [
            {
                "frente_pt": "é nova e alta",
                "verso_pt": "Verbo SER → características físicas gerais (idade, altura, constituição)",
                "zh_mo": "動詞 SER → 描述整體外貌特徵（年齡層、身高、體格）",
            },
            {
                "frente_pt": "tem o cabelo escuro · não tem barba",
                "verso_pt": "Verbo TER → partes e detalhes (cabelo, olhos, barba, bigode)",
                "zh_mo": "動詞 TER → 描述身體部位細節（頭髮、眼睛、鬍鬚）",
            },
        ],
    },
    {
        "id": "L1-S2",
        "ordem": 2,
        "tipo": "gramatica_quadro",
        "titulo_pt": "1. Verbo SER · Altura e constituição",
        "titulo_zh": "1. 動詞 SER · 身高與體格",
        "fala_guia_pt": "Usamos o verbo SER para dizer como é o corpo ou a altura de uma pessoa.",
        "fala_guia_zh": "我們用動詞 SER 來描述一個人的高矮與體型。",
        "tabela_conjugacao": {
            "verbo": "ser",
            "tempo": "Presente do Indicativo",
            "linhas": [
                {"pronome": "eu", "forma": "sou", "exemplo_pt": "Eu sou alto / alta.", "zh_mo": "我是高個子。"},
                {"pronome": "tu", "forma": "és", "exemplo_pt": "Tu és magro / magra.", "zh_mo": "你很瘦。"},
                {"pronome": "ele / ela / você", "forma": "é", "exemplo_pt": "O Diogo é alto. A Beatriz é baixa.", "zh_mo": "Diogo 很高；Beatriz 較矮。"},
                {"pronome": "nós", "forma": "somos", "exemplo_pt": "Nós somos fortes.", "zh_mo": "我們很強壯。"},
                {"pronome": "eles / elas / vocês", "forma": "são", "exemplo_pt": "Eles são altos.", "zh_mo": "他們很高。"},
            ],
        },
        "cartoes_revelar": [
            {"frente_pt": "alto ↔ baixo", "verso_pt": "Ele é alto. / Ela é baixa.", "zh_mo": "高 ↔ 矮（隨性別變 -o / -a）"},
            {"frente_pt": "magro ↔ gordo", "verso_pt": "O Rodrigo é magro. / O gato da Mei é gordo.", "zh_mo": "瘦 ↔ 胖（隨性別變 -o / -a）"},
            {"frente_pt": "forte (invariável em género)", "verso_pt": "O Diogo é forte. / A atleta é forte.", "zh_mo": "強壯（陰陽性同形：forte）"},
        ],
    },
    {
        "id": "L1-S3",
        "ordem": 3,
        "tipo": "vocabulario_contraste",
        "titulo_pt": "2. Verbo SER · Idade e aspeto geral",
        "titulo_zh": "2. 動詞 SER · 年齡層與整體外貌",
        "fala_guia_pt": "Atenção às palavras que mudam em -o / -a e às palavras que ficam sempre iguais!",
        "fala_guia_zh": "留意哪些形容詞會隨男女性別變 -o / -a，哪些字形保持不變！",
        "cartoes_revelar": [
            {"frente_pt": "novo / nova ↔ velho / velha", "verso_pt": "A Helena é nova. O avô é velho.", "zh_mo": "年輕 ↔ 年老"},
            {"frente_pt": "de meia-idade", "verso_pt": "O senhor Filipe é de meia-idade. (não muda!)", "zh_mo": "中年（陰陽性不變）"},
            {"frente_pt": "moreno / morena · bonito / bonita · feio / feia", "verso_pt": "A Eva é morena. O Diogo é moreno.", "zh_mo": "深膚色／黑髮 · 漂亮／英俊 · 醜"},
            {"frente_pt": "careca (usa SER!)", "verso_pt": "O senhor Filipe é careca. (Nunca «tem careca»!)", "zh_mo": "光頭（必須配動詞 SER：É careca！）"},
        ],
    },
    {
        "id": "L1-S4",
        "ordem": 4,
        "tipo": "gramatica_quadro",
        "titulo_pt": "3. Verbo TER · Cabelo, olhos, barba e bigode",
        "titulo_zh": "3. 動詞 TER · 頭髮、眼睛與鬍鬚",
        "fala_guia_pt": "Para falar do cabelo, dos olhos, da barba ou do bigode, usamos o verbo TER.",
        "fala_guia_zh": "描述頭髮、眼睛、鬍鬚或八字鬚時，使用動詞 TER（有）。",
        "tabela_conjugacao": {
            "verbo": "ter",
            "tempo": "Presente do Indicativo",
            "linhas": [
                {"pronome": "eu", "forma": "tenho", "exemplo_pt": "Eu tenho os olhos castanhos.", "zh_mo": "我有棕色眼睛。"},
                {"pronome": "tu", "forma": "tens", "exemplo_pt": "Tu tens o cabelo curto.", "zh_mo": "你留短髮。"},
                {"pronome": "ele / ela / você", "forma": "tem", "exemplo_pt": "Ele tem bigode. Ela não tem barba.", "zh_mo": "他有八字鬚。她沒有鬍鬚。"},
                {"pronome": "nós", "forma": "temos", "exemplo_pt": "Nós temos o cabelo escuro.", "zh_mo": "我們有一頭深色頭髮。"},
                {"pronome": "eles / elas / vocês", "forma": "têm", "exemplo_pt": "Eles têm os olhos verdes. (com acento circunflexo!)", "zh_mo": "他們有綠眼睛（注意複數 têm 帶 ^ 號！）"},
            ],
        },
        "cartoes_revelar": [
            {"frente_pt": "tem barba / tem bigode", "verso_pt": "O Filipe tem barba. O Lucas tem bigode.", "zh_mo": "有絡腮鬍鬚／有八字鬚"},
            {"frente_pt": "não tem barba nem bigode", "verso_pt": "«nem» junta duas negações: sem barba + sem bigode.", "zh_mo": "「não... nem...」表示既沒有鬍鬚也沒有八字鬚"},
        ],
    },
    {
        "id": "L1-S5",
        "ordem": 5,
        "tipo": "vocabulario_grelha",
        "titulo_pt": "4. Como é o cabelo?",
        "titulo_zh": "4. 怎樣描述頭髮？",
        "fala_guia_pt": "Combina o comprimento, a forma e a cor: «Tem o cabelo escuro, comprido e ondulado.»",
        "fala_guia_zh": "可同時組合長度、捲度與髮色：「有一頭深色長波浪髮。」",
        "cartoes_revelar": [
            {"frente_pt": "Comprimento / penteado", "verso_pt": "curto · comprido · com rabo-de-cavalo", "zh_mo": "短髮 · 長髮 · 束馬尾"},
            {"frente_pt": "Forma", "verso_pt": "liso · ondulado · encaracolado", "zh_mo": "直髮 · 波浪髮 · 捲髮"},
            {"frente_pt": "Cor do cabelo", "verso_pt": "escuro · claro · louro · ruivo", "zh_mo": "深色 · 淺色 · 金色 · 紅棕色"},
            {"frente_pt": "Pessoa loura / ruiva", "verso_pt": "Tem o cabelo louro = É louro / loura. · Tem o cabelo ruivo = É ruivo / ruiva.", "zh_mo": "既可說 Tem o cabelo louro，也可說 É louro/a"},
        ],
    },
    {
        "id": "L1-S6",
        "ordem": 6,
        "tipo": "vocabulario_contraste",
        "titulo_pt": "5. Os olhos e os óculos · Três verbos-chave",
        "titulo_zh": "5. 眼睛與眼鏡 · 三個核心動詞對比",
        "fala_guia_pt": "Repara na diferença entre É, TEM e USA antes de fazermos a Ficha!",
        "fala_guia_zh": "做工作紙前，分清 É、TEM、USA 三個動詞的配搭！",
        "cartoes_revelar": [
            {"frente_pt": "Tem os olhos…", "verso_pt": "castanhos · azuis · verdes · pretos", "zh_mo": "棕色 · 藍色 · 綠色 · 黑色眼睛"},
            {"frente_pt": "Usa óculos / Não usa óculos", "verso_pt": "A Helena usa óculos. O Diogo não usa óculos.", "zh_mo": "戴眼鏡 ／ 不戴眼鏡"},
            {"frente_pt": "Resumo rápido (É · TEM · USA)", "verso_pt": "É alta e nova. · Tem o cabelo escuro. · Usa óculos.", "zh_mo": "É + 特徵 · Tem + 頭髮/眼睛/鬍鬚 · Usa + 眼鏡"},
        ],
    },
]


EXERCICIOS_FICHA: List[Dict[str, object]] = [
    {
        "numero": 1,
        "id": "L1-E1",
        "tipo": "escolha_dupla",
        "pagina_sugerida": 1,
        "titulo_pt": "Escolher o verbo certo",
        "titulo_zh": "選出正確的動詞",
        "instrucao_pt": "Rodeia ou sublinha a palavra certa em cada frase.",
        "instrucao_zh": "在每句中圈出或劃出正確的動詞。",
        "nota_professor_pt": "Chamar a atenção para «é careca» (com SER) e para o acento em «têm» (plural).",
        # Índices das respostas corretas: [1, 1, 0, 0, 0, 1] -> zero alternância, zero ciclo,
        # ordem impressa das opções variada, distribuição 3x ter, 2x ser, 1x usar.
        "itens": [
            {
                "alinea": "a",
                "antes_pt": "A Mei",
                "opcoes": ["tem", "é"],
                "depois_pt": "alta e magra.",
                "correta_indice": 1,
                "resposta_pt": "é",
                "explicacao_pt": "Altura e constituição usam o verbo SER («é alta e magra»).",
            },
            {
                "alinea": "b",
                "antes_pt": "O senhor Filipe",
                "opcoes": ["é", "tem"],
                "depois_pt": "barba e olhos castanhos.",
                "correta_indice": 1,
                "resposta_pt": "tem",
                "explicacao_pt": "«Barba» e «olhos» são nomes: usam o verbo TER («tem barba»).",
            },
            {
                "alinea": "c",
                "antes_pt": "Eu",
                "opcoes": ["tenho", "sou"],
                "depois_pt": "o cabelo curto e liso.",
                "correta_indice": 0,
                "resposta_pt": "tenho",
                "explicacao_pt": "1.ª pessoa do singular de TER + «o cabelo»: «Eu tenho».",
            },
            {
                "alinea": "d",
                "antes_pt": "A Beatriz",
                "opcoes": ["usa", "é"],
                "depois_pt": "óculos na sala de aula.",
                "correta_indice": 0,
                "resposta_pt": "usa",
                "explicacao_pt": "Com «óculos» usamos «usa óculos» (nunca «é óculos»).",
            },
            {
                "alinea": "e",
                "antes_pt": "Os dois irmãos",
                "opcoes": ["têm", "são"],
                "depois_pt": "os olhos verdes.",
                "correta_indice": 0,
                "resposta_pt": "têm",
                "explicacao_pt": "3.ª pessoa do plural de TER: «Eles têm os olhos verdes».",
            },
            {
                "alinea": "f",
                "antes_pt": "O tio do Vasco não tem cabelo:",
                "opcoes": ["tem", "é"],
                "depois_pt": "careca.",
                "correta_indice": 1,
                "resposta_pt": "é",
                "explicacao_pt": "«Careca» é adjetivo em português: diz-se sempre «é careca».",
            },
        ],
    },
    {
        "numero": 2,
        "id": "L1-E2",
        "tipo": "associacao",
        "pagina_sugerida": 1,
        "titulo_pt": "Ligar cada descrição ao suspeito certo",
        "titulo_zh": "把外貌描述配對正確的人物",
        "instrucao_pt": "Lê as cinco descrições e escreve a letra do suspeito (A a F). Sobra uma opção!",
        "instrucao_zh": "閱讀五句描述並填寫對應人物字母（A 至 F）。有一個多餘選項！",
        "nota_professor_pt": "A opção D (#10 Diogo) é o distrator extra e não entra em nenhuma frase.",
        # 6 opções para 5 itens (+1 opção extra). Chave em ordem: C, F, B, A, E (D sobra).
        "opcoes": [
            {"letra": "A", "texto_pt": "N.º 8 · Filipe", "suspeito_id": "S08"},
            {"letra": "B", "texto_pt": "N.º 11 · Matilde", "suspeito_id": "S11"},
            {"letra": "C", "texto_pt": "N.º 1 · Lucas", "suspeito_id": "S01"},
            {"letra": "D", "texto_pt": "N.º 10 · Diogo", "suspeito_id": "S10"},
            {"letra": "E", "texto_pt": "N.º 2 · Clara", "suspeito_id": "S02"},
            {"letra": "F", "texto_pt": "N.º 4 · Beatriz", "suspeito_id": "S04"},
        ],
        "distrator_letra": "D",
        "itens": [
            {
                "numero_item": 1,
                "descricao_pt": "É alto e forte. Tem o cabelo louro e encaracolado e tem bigode.",
                "resposta_letra": "C",
                "explicacao_pt": "Só o n.º 1 (Lucas) tem o cabelo louro e bigode.",
            },
            {
                "numero_item": 2,
                "descricao_pt": "É baixa e magra. Tem o cabelo escuro e curto e usa óculos.",
                "resposta_letra": "F",
                "explicacao_pt": "A n.º 4 (Beatriz) é baixa, tem o cabelo escuro e usa óculos.",
            },
            {
                "numero_item": 3,
                "descricao_pt": "É baixa e não usa óculos. Tem o cabelo ruivo e os olhos azuis.",
                "resposta_letra": "B",
                "explicacao_pt": "A n.º 11 (Matilde) tem o cabelo ruivo e os olhos azuis.",
            },
            {
                "numero_item": 4,
                "descricao_pt": "É de meia-idade e alto. É careca, tem barba e usa óculos.",
                "resposta_letra": "A",
                "explicacao_pt": "O n.º 8 (Filipe) é careca e tem barba.",
            },
            {
                "numero_item": 5,
                "descricao_pt": "É alta e não usa óculos. Tem o cabelo escuro e liso, com rabo-de-cavalo.",
                "resposta_letra": "E",
                "explicacao_pt": "A n.º 2 (Clara) tem rabo-de-cavalo e não usa óculos.",
            },
        ],
    },
    {
        "numero": 3,
        "id": "L1-E3",
        "tipo": "banco_palavras",
        "pagina_sugerida": 2,
        "titulo_pt": "Completar as notas do Vasco",
        "titulo_zh": "選詞完成 Vasco 的採訪筆記",
        "instrucao_pt": "Completa as frases com cinco palavras da caixa. Há uma palavra a mais.",
        "instrucao_zh": "從詞語框中選出五個詞完成句子（有一個多餘詞語）。",
        "nota_professor_pt": "A palavra «comprido» sobra. Verificar a concordância de «loura» e «castanhos».",
        # Banco com 6 palavras para 5 espaços (+1 extra: 'comprido').
        # Índices usados por ordem: [5, 2, 0, 1, 4].
        "banco": ["ondulado", "castanhos", "forte", "comprido", "barba", "loura"],
        "palavra_extra": "comprido",
        "itens": [
            {
                "alinea": "a",
                "antes_pt": "A prima do Lucas tem o cabelo muito claro: ela é alta e",
                "depois_pt": ".",
                "resposta_pt": "loura",
            },
            {
                "alinea": "b",
                "antes_pt": "O monitor de desporto treina todos os dias; é alto e",
                "depois_pt": ".",
                "resposta_pt": "forte",
            },
            {
                "alinea": "c",
                "antes_pt": "O cabelo da Helena não é liso nem muito encaracolado: é",
                "depois_pt": ".",
                "resposta_pt": "ondulado",
            },
            {
                "alinea": "d",
                "antes_pt": "A Mei e o Diogo têm os olhos",
                "depois_pt": ".",
                "resposta_pt": "castanhos",
            },
            {
                "alinea": "e",
                "antes_pt": "O técnico do laboratório é careca, mas tem",
                "depois_pt": ".",
                "resposta_pt": "barba",
            },
        ],
    },
    {
        "numero": 4,
        "id": "L1-E4",
        "tipo": "desenhar_rosto",
        "pagina_sugerida": 2,
        "tarefa_assinatura": True,
        "titulo_pt": "Desenhar um rosto a partir da descrição",
        "titulo_zh": "根據葡文描述畫出人像（本課特色任務）",
        "instrucao_pt": "Lê o retrato da testemunha (o Artur) e desenha o rosto na moldura. No fim, verifica os três detalhes.",
        "instrucao_zh": "閱讀證人 Artur 的外貌描述，在畫框內畫出他的臉孔，最後核對三項細節。",
        "descricao_cartao_titulo_pt": "Testemunha do corredor · O Artur",
        "descricao_cartao_pt": (
            "«O Artur é novo e magro. Tem o cabelo escuro, curto e encaracolado. "
            "Usa óculos e tem bigode, mas não tem barba.»"
        ),
        "descricao_cartao_zh": "「Artur 年輕偏瘦。他有一頭深色短捲髮，戴眼鏡，有八字鬚，但沒有絡腮鬍鬚。」",
        "lista_verificacao_aluno": [
            "Desenhei cabelo curto e encaracolado (escuro).",
            "Desenhei óculos.",
            "Desenhei bigode (sem barba no queixo).",
        ],
        "retrato_alvo": {
            "id": "T-ARTUR",
            "nome": "Artur",
            "genero": "m",
            "tracos": {
                "idade": "novo",
                "altura": "alto",
                "constituicao": "magro",
                "pele_tom": "medio",
                "cabelo_cor": "escuro",
                "cabelo_comprimento": "curto",
                "cabelo_forma": "encaracolado",
                "olhos": "castanhos",
                "oculos": True,
                "barba": False,
                "bigode": True,
                "casaco_cor": "branco",
                "camisola_cor": "cinzento",
            },
        },
        "nota_professor_pt": (
            "Aceitar qualquer desenho claro que mostre os 3 traços obrigatórios: "
            "(1) cabelo curto e encaracolado, (2) óculos, (3) bigode sem barba."
        ),
    },
    {
        "numero": 5,
        "id": "L1-E5",
        "tipo": "eliminar_suspeitos",
        "pagina_sugerida": 2,
        "titulo_pt": "Aplicar a Pista 1 ao quadro do caso",
        "titulo_zh": "運用線索 1 排除不符合的人物",
        "instrucao_pt": (
            "Relê a Pista 1 («A pessoa é nova e alta. Tem o cabelo escuro e não tem barba nem bigode.»). "
            "Risca no quadro os 4 suspeitos que saem hoje, escreve quem são e quantos ficam."
        ),
        "instrucao_zh": "重讀線索 1，在人物表上劃掉今天不符合的 4 個人，寫出他們的名字／編號、原因及剩餘人數。",
        "linhas_em_branco_aluno": 4,
        "pergunta_final_pt": "Quantos suspeitos continuam no caso para a Lição 2?",
        "resposta_restantes": 8,
        "eliminados_solucao": [
            {
                "suspeito_id": "S01",
                "numero": 1,
                "nome": "Lucas",
                "motivo_curto_pt": "Tem o cabelo louro e tem bigode.",
            },
            {
                "suspeito_id": "S04",
                "numero": 4,
                "nome": "Beatriz",
                "motivo_curto_pt": "É baixa (não é alta).",
            },
            {
                "suspeito_id": "S08",
                "numero": 8,
                "nome": "Filipe",
                "motivo_curto_pt": "É de meia-idade, é careca e tem barba.",
            },
            {
                "suspeito_id": "S11",
                "numero": 11,
                "nome": "Matilde",
                "motivo_curto_pt": "É baixa e tem o cabelo ruivo.",
            },
        ],
        "nota_professor_pt": (
            "A ordem dos 4 suspeitos escrita pelo aluno é livre (#1, #4, #8 e #11). "
            "Confirmar em conjunto no modo «O caso» que restam exatamente 8 suspeitos (#2, #3, #5, #6, #7, #9, #10, #12)."
        ),
    },
]


# Rondas curtas para «Equipas» (1 a 4 equipas; zero escrita no quadro pelo professor).
# Índices das opções certas: [1, 2, 0, 2, 2, 1] -> A=1, B=2, C=3 (sem ciclos nem alternância).
RONDAS_EQUIPAS: List[Dict[str, object]] = [
    {
        "id": "L1-Q1",
        "categoria_pt": "Quem é?",
        "categoria_zh": "猜猜是誰？",
        "pergunta_pt": "É alta, não usa óculos e tem o cabelo escuro e encaracolado. Quem é?",
        "pergunta_zh": "她身材高、不戴眼鏡，有一頭深色長捲髮。她是誰？",
        "opcoes": ["N.º 2 · Clara", "N.º 6 · Eva", "N.º 9 · Inês"],
        "correta_indice": 1,
        "explicacao_pt": "É a n.º 6 (Eva)! A Clara tem cabelo liso com rabo-de-cavalo e a Inês usa óculos.",
    },
    {
        "id": "L1-Q2",
        "categoria_pt": "Caça ao erro!",
        "categoria_zh": "找出語法正確的一句！",
        "pergunta_pt": "Qual destas três frases está correta em português?",
        "pergunta_zh": "以下哪一句葡文是正確的？",
        "opcoes": [
            "O senhor Filipe tem careca.",
            "O senhor Filipe usa careca.",
            "O senhor Filipe é careca.",
        ],
        "correta_indice": 2,
        "explicacao_pt": "Diz-se sempre «é careca» (com o verbo SER).",
    },
    {
        "id": "L1-Q3",
        "categoria_pt": "Quem é?",
        "categoria_zh": "猜猜是誰？",
        "pergunta_pt": "É novo, alto e forte. Tem o cabelo escuro, curto e liso, e não usa óculos. Quem é?",
        "pergunta_zh": "他年輕、高大強壯，深色短直髮，不戴眼鏡。他是誰？",
        "opcoes": ["N.º 10 · Diogo", "N.º 5 · André", "N.º 12 · Tomás"],
        "correta_indice": 0,
        "explicacao_pt": "É o n.º 10 (Diogo)! O André e o Tomás usam óculos.",
    },
    {
        "id": "L1-Q4",
        "categoria_pt": "Caça ao erro!",
        "categoria_zh": "找出正確動詞形式！",
        "pergunta_pt": "Completa: «A Helena e a Inês ______ óculos e ______ o cabelo comprido.»",
        "pergunta_zh": "填空：「Helena 和 Inês 戴眼鏡，而且留長髮。」",
        "opcoes": [
            "são … tem",
            "usam … tem",
            "usam … têm",
        ],
        "correta_indice": 2,
        "explicacao_pt": "No plural («elas»), o verbo TER escreve-se «têm» com acento circunflexo!",
    },
    {
        "id": "L1-Q5",
        "categoria_pt": "Quem sai na Pista 1?",
        "categoria_zh": "誰不符合線索 1？",
        "pergunta_pt": "Três suspeitos têm o cabelo escuro. Qual deles SAI na Pista 1 porque é baixa?",
        "pergunta_zh": "以下三人都是深色頭髮，哪一位因為身材較矮而在線索 1 被排除？",
        "opcoes": ["N.º 7 · Helena", "N.º 2 · Clara", "N.º 4 · Beatriz"],
        "correta_indice": 2,
        "explicacao_pt": "A n.º 4 (Beatriz) é baixa; a Helena e a Clara são altas.",
    },
    {
        "id": "L1-Q6",
        "categoria_pt": "Opostos rápidos",
        "categoria_zh": "反義詞快答",
        "pergunta_pt": "Qual é o par de palavras opostas (antónimos) correto?",
        "pergunta_zh": "哪一組是正確的反義詞配搭？",
        "opcoes": [
            "curto ↔ liso",
            "comprido ↔ curto",
            "louro ↔ ondulado",
        ],
        "correta_indice": 1,
        "explicacao_pt": "Comprimento: «comprido ↔ curto» (liso/ondulado/encaracolado são formas; louro/escuro são cores).",
    },
]


GANCHO_PROXIMA_LICAO: Dict[str, str] = {
    "titulo_pt": "Gancho para a Lição 2 · Ainda faltam 8 suspeitos!",
    "titulo_zh": "下一課預告 · 還剩下 8 位嫌疑人物！",
    "texto_pt": (
        "Boa! Já riscámos 4 pessoas, mas ainda há 8 suspeitos altos, novos e de cabelo escuro. "
        "Na próxima aula, uma colega lembra-se da ROUPA e das CORES da pessoa que levou a mochila!"
    ),
    "texto_zh": (
        "太好了！我們已排除了 4 人，但還有 8 個年輕、高個子、深色頭髮的人。"
        "下一堂課，有同學記起了那個人的衣著與顏色！"
    ),
}


# Lista canónica de palavras e frases PT-PT para gravação offline com `say -v Joana`.
FRASES_AUDIO_LICAO_1: List[Dict[str, str]] = [
    {
        "id": "aud-guia-ola",
        "texto_pt": "Olá! Sou o Vasco, do jornal da escola. Vamos ajudar a Mei a encontrar a mochila!",
    },
    {
        "id": "aud-pista-1",
        "texto_pt": "Pista um. A pessoa é nova e alta. Tem o cabelo escuro e não tem barba nem bigode.",
    },
    {
        "id": "aud-ser-paradigma",
        "texto_pt": "Verbo ser. Eu sou, tu és, ele é, ela é, nós somos, eles são.",
    },
    {
        "id": "aud-ter-paradigma",
        "texto_pt": "Verbo ter. Eu tenho, tu tens, ele tem, ela tem, nós temos, eles têm.",
    },
    {
        "id": "aud-ex-altura",
        "texto_pt": "Ele é alto e forte. Ela é baixa e magra.",
    },
    {
        "id": "aud-ex-idade-careca",
        "texto_pt": "A Helena é nova. O senhor Filipe é de meia-idade, é careca e tem barba.",
    },
    {
        "id": "aud-ex-cabelo",
        "texto_pt": "Tem o cabelo curto e liso. Tem o cabelo comprido, ondulado ou encaracolado.",
    },
    {
        "id": "aud-ex-cores-cabelo",
        "texto_pt": "Cabelo escuro, cabelo claro, cabelo louro, cabelo ruivo, ou com rabo-de-cavalo.",
    },
    {
        "id": "aud-ex-olhos-oculos",
        "texto_pt": "Tem os olhos castanhos, azuis, verdes ou pretos. Usa óculos.",
    },
    {
        "id": "aud-ex4-artur",
        "texto_pt": "O Artur é novo e magro. Tem o cabelo escuro, curto e encaracolado. Usa óculos e tem bigode, mas não tem barba.",
    },
    {
        "id": "aud-gancho-l2",
        "texto_pt": "Ainda há oito suspeitos! Na próxima aula, vamos descobrir a roupa e as cores.",
    },
]


LICAO_1: Dict[str, object] = {
    "numero": 1,
    "id": "licao-1",
    "titulo_pt": "Lição 1 · Como é a pessoa?",
    "titulo_zh": "第一課 · 這個人外貌如何？",
    "subtitulo_pt": "Descrição física · Verbos ser, ter e usar · Pista 1 do caso",
    "subtitulo_zh": "外貌描述 · 動詞 ser、ter 與 usar · 案件線索 1",
    "cabecalho_ficha": {
        "escola": "Escola Luso-Chinesa Técnico-Profissional",
        "titulo_documento": "Português (Apoio) · SC1 — Unidade 2 · Lição 1: Como é a pessoa?",
        "linha_aluno": "Nome: ____________________   Turma: ______   N.º: ____   Data: ____/____/______",
    },
    "objetivos_pt": [
        "Descrever a altura, a idade e a constituição física com o verbo SER.",
        "Descrever o cabelo, os olhos, a barba e o bigode com o verbo TER (e «usar óculos»).",
        "Ler a Pista 1 e eliminar 4 suspeitos no quadro do caso (12 → 8).",
    ],
    "objetivos_zh": [
        "用動詞 SER 描述身高、年齡層與體格（包括 é careca）。",
        "用動詞 TER 描述髮型、髮色、眼睛及鬍鬚（以及 usa óculos）。",
        "讀懂線索 1，從 12 位人物中排除 4 人（12 → 8）。",
    ],
    "etapas": [
        {"ordem": 1, "chave": "pista", "nome_pt": "1. A Pista", "nome_zh": "1. 讀線索"},
        {"ordem": 2, "chave": "ensinar", "nome_pt": "2. Ensinar", "nome_zh": "2. 學新知"},
        {"ordem": 3, "chave": "ficha", "nome_pt": "3. Ficha", "nome_zh": "3. 做練習"},
        {"ordem": 4, "chave": "caso", "nome_pt": "4. O Caso (12 → 8)", "nome_zh": "4. 排除人物"},
        {"ordem": 5, "chave": "gancho", "nome_pt": "5. Próxima Pista", "nome_zh": "5. 下課預告"},
    ],
    "pista_numero": 1,
    "slides_ensinar": SLIDES_ENSINAR,
    "exercicios_ficha": EXERCICIOS_FICHA,
    "rondas_equipas": RONDAS_EQUIPAS,
    "gancho_proxima_licao": GANCHO_PROXIMA_LICAO,
    "frases_audio": FRASES_AUDIO_LICAO_1,
}
