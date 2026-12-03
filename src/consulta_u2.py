"""Dados de consulta rápida e Mini-Lab gramatical da Unidade 2 (estilo SG1 Consulta).

Permite ao professor projetar quadros de referência, clicar para ouvir e alternar
exemplos ao vivo (ser vs. estar, concordância de cores, estar com = ter, verbos -er/-ir).
"""
from __future__ import annotations

from typing import Dict

CONSULTA_U2: Dict[str, object] = {
    "titulo_pt": "Consulta rápida · Unidade 2",
    "titulo_zh": "第二單元文法與詞彙總覽（課堂即時查詢）",
    "subtitulo_pt": "Toca nos botões para mostrar exemplos ao vivo e ouvir a pronúncia PT-PT.",
    "subtitulo_zh": "點擊按鈕即時切換文法對比例句並收聽葡式葡語發音。",
    "quadros_verbos": [
        {
            "titulo_pt": "SER · Características permanentes e lugar fixo",
            "titulo_zh": "SER · 永久特徵與固定地點",
            "cor": "#ffdd61",
            "linhas": [
                ["eu", "sou", "Sou alto / simpática."],
                ["tu", "és", "És magro / calmo."],
                ["ele / ela / você", "é", "É careca. A biblioteca é no 1.º andar."],
                ["nós", "somos", "Somos amigos."],
                ["eles / elas / vocês", "são", "Os ténis são azuis."],
            ],
        },
        {
            "titulo_pt": "ESTAR · Estado hoje e lugar temporário",
            "titulo_zh": "ESTAR · 今日暫時狀態與暫時位置",
            "cor": "#88dad9",
            "linhas": [
                ["eu", "estou", "Estou cansado / com sede."],
                ["tu", "estás", "Estás na biblioteca."],
                ["ele / ela / você", "está", "Hoje está nervoso. Está no bar."],
                ["nós", "estamos", "Estamos contentes."],
                ["eles / elas / vocês", "estão", "Estão com fome."],
            ],
        },
        {
            "titulo_pt": "TER · Cabelo, olhos, barba e sensações",
            "titulo_zh": "TER · 頭髮、眼睛、鬍鬚及身體感受",
            "cor": "#bbec80",
            "linhas": [
                ["eu", "tenho", "Tenho o cabelo escuro."],
                ["tu", "tens", "Tens os olhos castanhos."],
                ["ele / ela / você", "tem", "Tem barba. Tem sede (= está com sede)."],
                ["nós", "temos", "Temos frio hoje."],
                ["eles / elas / vocês", "têm", "Têm o cabelo comprido."],
            ],
        },
        {
            "titulo_pt": "Verbos regulares -ER e -IR (Presente)",
            "titulo_zh": "-ER 與 -IR 規則動詞現在式",
            "cor": "#ffa8c0",
            "linhas": [
                ["eu (-o / -o)", "bebo · parto", "Bebo água. Abro a mochila."],
                ["tu (-es / -es)", "bebes · partes", "Comes uma sandes. Decides agora."],
                ["ele / ela (-e / -e)", "bebe · parte", "A Helena escreve no caderno."],
                ["nós (-emos / -imos)", "bebemos · partimos", "Corremos no pátio. Abrimos a porta."],
                ["eles / elas (-em / -em)", "bebem · partem", "Eles respondem e dividem bolachas."],
            ],
        },
    ],
    "mini_labs": [
        {
            "id": "ser-estar",
            "titulo_pt": "Mini-Lab 1 · SER (sempre) vs. ESTAR (hoje / agora)",
            "titulo_zh": "互動實驗室 1 · SER（長期）vs. ESTAR（今日／此刻）",
            "casos": [
                {"label": "Carácter vs. Hoje", "ser": "O Miguel é calmo.", "estar": "Mas hoje está nervoso!", "regra": "SER = carácter habitual · ESTAR = estado temporário hoje.", "zh": "平時冷靜（ser），但今天很緊張（estar）。"},
                {"label": "Alegre vs. Triste", "ser": "As alunas são alegres.", "estar": "Hoje estão cansadas.", "regra": "Concorda sempre o adjetivo em género e número!", "zh": "形容詞必須配合陰陽性及單複數。"},
                {"label": "Lugar fixo vs. Pessoa", "ser": "A biblioteca é / fica no 1.º andar.", "estar": "A Helena está na biblioteca agora.", "regra": "Edifícios/salas = SER ou FICAR · Pessoas/objetos = ESTAR.", "zh": "房間／建築固定位置用 ser/ficar；人或物件此刻位置用 estar。"},
                {"label": "Sensações físicas", "ser": "Tenho sede / fome / frio / sono.", "estar": "Estou com sede / fome / frio / sono.", "regra": "TER + nome = ESTAR COM + nome (sem artigo!).", "zh": "ter + 名詞 = estar com + 名詞（意思相同！）。"},
            ],
        },
        {
            "id": "er-ir",
            "titulo_pt": "Mini-Lab 2 · Terminações -ER vs. -IR",
            "titulo_zh": "互動實驗室 2 · -ER 與 -IR 詞尾對比",
            "casos": [
                {"label": "beber (-er)", "ser": "eu bebo · tu bebes · ele bebe", "estar": "nós bebemos · eles bebem", "regra": "Nos verbos em -er, «nós» termina em -emos.", "zh": "-er 動詞的 nós 詞尾為 -emos。"},
                {"label": "escrever (-er)", "ser": "eu escrevo · tu escreves · ela escreve", "estar": "nós escrevemos · elas escrevem", "regra": "«A Helena bebe água e escreve no caderno.»", "zh": "例：Helena 喝水並在筆記本寫字。"},
                {"label": "partir (-ir)", "ser": "eu parto · tu partes · ele parte", "estar": "nós partimos · eles partem", "regra": "Nos verbos em -ir, só muda «nós» (-imos)!", "zh": "-ir 動詞與 -er 幾乎相同，只有 nós 變 -imos！"},
                {"label": "abrir / dividir (-ir)", "ser": "eu abro · ela abre · ele divide", "estar": "nós abrimos · eles dividem", "regra": "«O Diogo divide bolachas. A Helena abre a mochila.»", "zh": "例：Diogo 分餅乾；Helena 打開書包。"},
            ],
        },
    ],
}
