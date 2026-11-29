#!/usr/bin/env python3
"""Build drone_study/index.html from the quiz template + old drone app data (read-only sources)."""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path('/workspace/drone_study')
TPL = Path('/workspace/quiz_app_template/quiz-app-template.html')
OLD = ROOT / 'tools/old_extract.json'   # node tools/extract_old.js で /workspace/drone_app/index.html から抽出
K5 = Path('/tmp/k5.txt')
if not K5.exists():
    subprocess.run(['pdftotext', '-layout', '/workspace/user_eval/kyosoku5.pdf', str(K5)], check=True)

o = json.loads(OLD.read_text())
DB = o['kyosokuDatabase']; HINTS = o['POINT_HINTS']; REF = o['questionReferenceDetails']; WR = o['WRONG_OPTION_REASONS']

CH_NAMES = {2: '無人航空機操縦者の心得', 3: '無人航空機に関する規則', 4: '無人航空機のシステム',
            5: '無人航空機の操縦者及び運航体制', 6: '運航上のリスク管理'}
EGOV = '<a href="https://laws.e-gov.go.jp/law/327AC0000000231" target="_blank" rel="noopener noreferrer">航空法（e-Gov法令検索）</a>'

# ---- 航空法の条文（e-Gov 現行条文で本文を確認したものだけ） ----
CAT = '第132条の85・第132条の86第2項（規制対象の空域と方法）、第132条の87（「特定飛行」の定義）'
IIB = '第132条の85第1項〜第3項・第132条の86第2項〜第4項（技能証明＋機体認証の場合の扱いと、許可・承認が必要な場合）'
LAW = {
 'V2Q0008': '第132条の53（技能証明の取消し、又は1年以内の効力停止）',
 'V2Q0011': '第132条の88第1項（飛行計画の通報。あらかじめ通報が困難な場合は開始後でも可）',
 'V2Q0015': '第132条の54（技能証明書の携帯）・第132条の89（飛行日誌）',
 'V2Q0017': '第132条の90第1項（事故時の飛行中止・負傷者の救護など危険防止の措置）',
 'V2Q0021': '第132条の90（事故時の危険防止の措置と、国土交通大臣への報告）',
 'V2Q0025': '第2条第22項（無人航空機の定義。除外される重量などは国土交通省令）',
 'V2Q0027': CAT, 'V2Q0028': CAT,
 'V2Q0029': '第132条の85第1項・第132条の86第2項（立入管理措置なしは一等＋第一種機体認証に限る）、第132条の87（「特定飛行」の定義）',
 'V2Q0030': '第132条の13（機体認証。有効期間は第10項で国土交通大臣が定める）',
 'V2Q0031': '第132条の51第1項（技能証明の有効期間は3年）',
 'V2Q0202': '第132条の51第1項（技能証明の有効期間は3年）',
 'V2Q0032': '第2条第17項（「計器飛行方式」の定義）',
 'V2Q0033': '第132条の6（登録の更新。期間は国土交通省令）',
 'V2Q0034': '第132条の5（登録記号の表示等の義務。表示の方法は国土交通省令）',
 'V2Q0035': '第132条の5（登録記号の表示等の義務。表示の方法は国土交通省令）',
 'V2Q0036': '第132条の5（登録記号を識別するための措置。リモートIDの細目は国土交通省令）',
 'V2Q0037': '第132条の5（登録記号を識別するための措置。リモートIDの細目は国土交通省令）',
 'V2Q0038': '第132条の85第1項第1号（航空機の航行の安全に影響を及ぼすおそれがある空域）・第132条の86第1項第2号（飛行前の確認）',
 'V2Q0039': '第132条の85第1項第1号（空域の具体的な範囲は国土交通省令）',
 'V2Q0050': '第132条の85第1項第1号（空域の具体的な範囲は国土交通省令）',
 'V2Q0040': '第132条の85第1項第2号（人又は家屋の密集している地域の上空）',
 'V2Q0041': '第132条の86第2項第1号（日出から日没までの間に飛行）',
 'V2Q0042': '第132条の86第2項第2号（目視により常時監視）',
 'V2Q0043': '第132条の86第2項第3号（人又は物件との距離。距離は国土交通省令）',
 'V2Q0044': '第132条の86第2項第3号（人又は物件との距離。距離は国土交通省令）',
 'V2Q0045': '第132条の86第2項第4号（多数の者の集合する催しの上空）',
 'V2Q0047': '第132条の86第2項第5号（危険物の輸送）',
 'V2Q0048': '第132条の86第2項第6号（物件の投下）',
 'V2Q0049': '第132条の92（捜索、救助等のための特例）',
 'V2Q0051': '第132条の85第4項第1号・第132条の86第5項第1号（係留して飛行範囲を制限する場合の例外）',
 'V2Q0057': '第132条の51第2項（有効期間の更新。申請の期間は国土交通省令）',
 'V2Q0058': '第132条の51第3項（無人航空機更新講習の修了）',
 'V2Q0157': '第132条の86第1項第1号（アルコール又は薬物の影響下での飛行禁止）',
 'V2Q0197': '第132条の45第1号（16歳に満たない者は申請できない）',
 'V2Q0198': '第132条の45第2号（拒否された日から1年）',
 'V2Q0199': '第132条の45第3号（取り消された日から2年）',
 'V2Q0201': '第132条の50（登録講習機関の講習修了者の試験の免除）',
 'V2Q0203': '第132条の90第1項第1号（人の死傷又は物件の損壊。重傷以上などの基準は国土交通省令）',
 'V2Q0204': '第132条の90第1項第1号（人の死傷又は物件の損壊）',
 'V2Q0205': '第132条の91（事故が発生するおそれがある事態＝重大インシデントの報告。対象は国土交通省令）',
 'V2Q0206': '第132条の91（重大インシデントの報告。対象は国土交通省令）',
 'V2Q0207': '第132条の91（重大インシデントの報告。対象は国土交通省令）',
 'V2Q0212': '第132条の2（登録を受けていない無人航空機の飛行禁止）・第157条の7第1項第1号（罰則）',
 'V2Q0213': '第157条の9第1項第12号（飛行前の確認をしない飛行など：50万円以下の罰金）・第157条の11（技能証明書の不携帯・飛行日誌の不備：10万円以下の罰金）',
 'V2Q0214': '第132条の13第3項（使用の条件の指定）',
 'V2Q0215': '第132条の85第3項・第132条の86第4項（立入管理措置を講じた上での飛行で講ずべき措置。内容は国土交通省令）',
 'V2Q0216': IIB, 'V2Q0217': IIB,
 'V2Q0218': '第132条の86第1項第4号（他人に迷惑を及ぼす方法での飛行の禁止）',
}
LAW_NOTE = {
 'V2Q0212': '※2025年6月の刑法改正で、法令上の「懲役」は「拘禁刑」になりました（教則第5版の表は「懲役」のまま）。',
}
HINT_ADD = {
 'V2Q0213': '補足: 教則の罰則表では、飛行前の確認をせずに飛行させたときは「50万円以下の罰金」。10万円以下の罰金は、技能証明書を携帯しない特定飛行や飛行日誌の不備（教則3.1.2 p.24）。',
}

# ---- 比較カード（選択肢の本文で対応づけ。記号は build 時に決める） ----
CMPDEF = {
 'V2Q0027': {'立入管理措置を講じたうえで行う特定飛行': 'カテゴリーⅡ。特定飛行のうち、立入管理措置を講じたうえで行うもの。',
             '第三者の上空において実施する特定飛行': 'カテゴリーⅢ。立入管理措置を講じない＝第三者上空の特定飛行。最もリスクが高い。',
             'いずれの特定飛行にも該当しない飛行': 'カテゴリーⅠ。特定飛行に当たらないので、航空法上は特段の手続き不要。'},
 'V2Q0029': {'立入管理措置を講じずに第三者上空で行う特定飛行': 'カテゴリーⅢ。立入管理措置なし＝第三者上空。一等＋第一種機体認証＋許可・承認が必要。',
             '補助者の配置により立入管理措置を講じて行う特定飛行': 'カテゴリーⅡ。立入管理措置を講じたうえで行う特定飛行。',
             '特定飛行のいずれにも該当しない目視内での飛行': 'カテゴリーⅠ。特定飛行に当たらない飛行。'},
 'V2Q0032': {'航空交通管制機関の指示等に常時従って行う飛行の方式': '計器飛行方式（IFR）。管制の指示等に「常時」従う。旅客機など。',
             '航空機の操縦者自身の判断に基づいて行う飛行の方式': '有視界飛行方式（VFR）。操縦者の判断で飛ぶ。小型機や回転翼機に多い。',
             '空港周辺を飛ぶ間に限り管制の指示等に従う飛行の方式': 'VFRの航空機の説明。VFRでも空港とその周辺では管制の指示等に従う。'},
 'V2Q0105': {'ピッチ': '機首を上げ下げする回転。', 'ロール': '機体を左右に傾ける回転（ロール角＝バンク角）。', 'ヨー': '上から見たときの、機首の左右の回転（ヨー角＝方位角）。'},
 'V2Q0106': {'ピッチ': '機首を上げ下げする回転。', 'ロール': '機体を左右に傾ける回転（ロール角＝バンク角）。', 'ヨー': '上から見たときの、機首の左右の回転（ヨー角＝方位角）。'},
 'V2Q0112': {'直交3軸方向の並進運動の加速度': '加速度センサの説明。速度の変化量を検出する。',
             '単位時間当たりの回転角度の変化': 'ジャイロセンサの説明。傾きや向きの変化を検出する。',
             '地球の磁力から求める機体の方位': '地磁気センサの説明。地球の磁力で方位を測る。'},
 'V2Q0113': {'機体の回転角速度を検出する': 'ジャイロセンサの説明（回転角度の変化）。',
             '機体の向いている方位を検出する': '地磁気センサの説明（地球の磁力で方位）。',
             '機体の速度の変化量を検出する': '加速度センサの説明（3軸方向の並進運動＝速度の変化量）。'},
 'V2Q0115': {'機体の方位を測定する': '地磁気センサの役割。',
             '機体の位置を測定する': 'GNSS受信機の役割（衛星の電波で位置を求める）。',
             '機体の高度を測定する': '高度センサ（気圧センサなど）の役割。'},
 'V2Q0117': {'W（電圧×電流）': '出力の単位。放電時電圧×電流。', 'Ah（電流×時間）': '容量の単位。電流×時間。',
             'V（セル当たりの電圧×セル数）': '電圧の単位。セル当たりの電圧×セル数。'},
 'V2Q0162': {'意思決定': '5つのCRMスキル（ノンテクニカルスキル）の1つ。', '状況認識': '5つのCRMスキル（ノンテクニカルスキル）の1つ。',
             '操縦技量': 'テクニカルスキル。CRMスキル（状況認識・意思決定・ワークロード管理・チームワーク・コミュニケーション）には入らない。'},
 'V2Q0176': {'m/s': '速さの単位（風速など）。', 'hPa': '気圧の単位（ヘクトパスカル）。', 'Ah': 'バッテリー容量の単位（電流×時間）。'},
 'V2Q0216': {'カテゴリーⅡA飛行': '空港周辺・150m以上・催し上空・危険物・物件投下・25kg以上。技能証明＋機体認証でも許可・承認が必要。',
             'カテゴリーⅡB飛行': 'ⅡA以外のカテゴリーⅡ。技能証明＋機体認証なら手続き不要（飛行マニュアルを作成・遵守）。',
             'カテゴリーⅢ飛行': '第三者上空。一等＋第一種機体認証に加え、許可・承認が必要。'},
}

# ---- 教則のページ番号（pdftotext -layout の本文ページ） ----
L = K5.read_text().split('\n')
MARKS = [(i + 1, int(l.strip())) for i, l in enumerate(L) if re.fullmatch(r'\s{10,}\d{1,3}\s*', l)]
def page_of(pattern):
    for i, l in enumerate(L):
        if re.search(pattern, l):
            for n, p in MARKS:
                if n >= i + 1:
                    return p
    raise SystemExit('page not found: ' + pattern)

LET = ['a', 'b', 'c', 'd']
REMAP_HAZ = re.compile(r'(^|[^a-zA-Z0-9_§])([a-d])(?=[\.．、])', re.M)
def safe(s):
    # remapChoiceLetters が「c.」などを選択肢記号と誤認しないよう、教則の項番「4）c.」を「4）c」に直す
    return REMAP_HAZ.sub(lambda m: m.group(1) + m.group(2) + '\u200b', s) if REMAP_HAZ.search(s) else s

questions = []
counters = {}
stats = {'law': 0, 'hint_letter_rewrites': 0, 'hint_added': 0, 'konkyo': 0}
LETTER_REF = re.compile(r'選択肢\s*[ア-エA-Da-d1-4１-４]|[①②③]番|[1-4１-４]番目|(?<![A-Za-z])[A-D](?:は|が|の選択肢)')
for q in sorted(DB, key=lambda x: (int(x['chapter'][0]), x['id'])):
    code = q['code']; ch = int(q['chapter'][0]); ref = REF[code]
    counters[ch] = counters.get(ch, 0) + 1
    opts = q['options']; ans = q['answer']
    choices = {LET[i]: t for i, t in enumerate(opts)}
    correct = opts[ans]
    basis = q['basis']
    body, _, bref = basis.partition('【根拠】')
    lines = [f'答え：「{correct}」', body.strip()]
    wr = WR.get(code, {})
    others = [t for i, t in enumerate(opts) if i != ans and t in wr]
    if others:
        lines.append('')
        lines.append('ほかの選択肢：')
        for t in others:
            lines.append(f'●「{t}」\n　→ {wr[t]["reason"]}')
    if ref.get('appNotes'):
        lines.append('')
        lines.append('📝 要点（アプリでまとめたもの）：' + ' / '.join(ref['appNotes']))
    sch = int(str(ref.get('section') or ch)[0])
    k = [f'【根拠】{bref.strip()}', f'（教則 第{sch}章「{CH_NAMES[sch]}」）']
    quotes = []
    for t in others:
        qu = wr[t].get('quote'); pg = wr[t].get('page')
        if qu and (qu, pg) not in quotes:
            quotes.append((qu, pg))
    for qu, pg in quotes:
        k.append(f'教則の記述：「{qu}」' + (f'（p.{pg}）' if pg else ''))
    if code in LAW:
        k.append(f'航空法 {LAW[code]}')
        if code in LAW_NOTE: k.append(LAW_NOTE[code])
        k.append(EGOV)
        stats['law'] += 1
    stats['konkyo'] += 1
    expl = '\n'.join(lines) + '\n' + '\n'.join(k)
    hl = list(HINTS[code]['lines'])
    for x in hl:
        if LETTER_REF.search(x):
            print('LETTER REF IN HINT', code, x, file=sys.stderr)
    if code in HINT_ADD:
        hl.append(HINT_ADD[code]); stats['hint_added'] += 1
    item = {
        'id': f'{ch}-{counters[ch]}', 'code': code, 'chapter': ch, 'chapter_name': CH_NAMES[ch],
        'number': counters[ch], 'section': q['chapter'],
        'question': q['question'], 'choices': choices, 'answer': LET[ans],
        'explanation': safe(expl), 'hint': '\n'.join(hl),
        'source_page': ref.get('pdfPage'), 'printed_page': ref.get('printPage'),
    }
    questions.append(item)

CMP = {}
byCode = {x['code']: x for x in questions}
for code, m in CMPDEF.items():
    x = byCode[code]; inv = {v: k for k, v in x['choices'].items()}
    assert set(m) == set(inv), (code, set(m) ^ set(inv))
    CMP[x['id']] = [{'c': inv[t], 't': txt} for t, txt in m.items()]

P = page_of
refTable = {
 'enabled': True,
 'title': '🛩️ 早見表（二等学科の要点）',
 'homeButton': '早見表を見る',
 'homeLead': '飛行カテゴリー、特定飛行、覚えたい数字・期間、事故と重大インシデント、罰則を、教則第5版から表にしました。問題を解く前でも見られます。',
 'lead': '国土交通省「無人航空機の飛行の安全に関する教則（第5版）」の記載だけでまとめています。ページは教則の本文ページです。',
 'sections': [
  {'id': 'refCat', 'jump': 'カテゴリー', 'title': '飛行カテゴリー（Ⅰ・Ⅱ・Ⅲ）と手続き',
   'lead': f'特定飛行かどうか、立入管理措置を講じるかどうかで分かれます（教則3.1.1 p.{P("カテゴリーⅠ飛行」という")}〜{P("により可能となる。$")}）。',
   'cards': [
     {'title': 'カテゴリーⅠ（レベル1・2）', 'class': 'cool', 'dl': [
        {'dt': '中身', 'dd': '特定飛行に当たらない飛行'},
        {'dt': '手続き', 'dd': '航空法上は特段の手続き不要'}]},
     {'title': 'カテゴリーⅡB', 'class': 'cool', 'dl': [
        {'dt': '中身', 'dd': '立入管理措置を講じたうえで行う特定飛行のうち、ⅡA以外（例：DID上空、夜間、目視外、人・物件から30m未満）'},
        {'dt': '手続き', 'dd': '技能証明＋機体認証があれば特段の手続きなし。ただし飛行マニュアルを作成し遵守する（安全確保措置）。どちらかが無ければ許可・承認'}]},
     {'title': 'カテゴリーⅡA', 'class': 'warm', 'dl': [
        {'dt': '中身', 'dd': '立入管理措置ありの特定飛行のうち、空港周辺・高度150m以上・催し場所上空・危険物輸送・物件投下・最大離陸重量25kg以上'},
        {'dt': '手続き', 'dd': '技能証明＋機体認証があっても、運航管理の方法の審査を受けて許可・承認が必要'}]},
     {'title': 'カテゴリーⅢ（レベル4）', 'class': 'warm', 'dl': [
        {'dt': '中身', 'dd': '立入管理措置を講じない特定飛行＝第三者上空。最もリスクが高い'},
        {'dt': '手続き', 'dd': '一等の技能証明＋第一種機体認証に加え、運航管理の方法の審査を受けて許可・承認'},
        {'dt': '覚え方', 'dd': 'Ⅲは「一等・第一種・許可承認」の3点セット。二等で飛べるのはⅡまで。', 'memo': True}]},
   ],
   'note': 'レベル3.5飛行は、無人地帯での目視外飛行としてカテゴリーⅡに含まれます（教則3.1.2）。'},
  {'id': 'refTokutei', 'jump': '特定飛行', 'title': '特定飛行（規制対象の空域と方法）',
   'lead': f'次のどれか1つにでも当たれば「特定飛行」です（教則3.1.1 p.{P("規制対象となる飛行の空域")}）。',
   'table': {'headers': ['区分', '内容'], 'rows': [
     ['空域', '空港等の周辺の上空'],
     ['空域', '緊急用務空域（消防・救助・警察業務などの航空機のための空域）'],
     ['空域', '地表又は水面から150m以上の高さ'],
     ['空域', '人口集中地区（DID）の上空（工業専用地域内の区域の上空を除く）'],
     ['方法', '夜間飛行（日没後から日出まで）'],
     ['方法', '目視外飛行'],
     ['方法', '第三者又は第三者の物件から30m未満'],
     ['方法', '多数の者の集合する催し場所の上空'],
     ['方法', '危険物の輸送'],
     ['方法', '物件の投下']]},
   'note': '空域4つ＋方法6つ＝10種類。'},
  {'id': 'refNum', 'jump': '数字・期間', 'title': '覚えたい数字・期間',
   'table': {'headers': ['項目', '数字', '教則'], 'rows': [
     ['無人航空機の重量', '100g以上（本体＋バッテリー）', f'p.{P("100 グラム以上")}'],
     ['登録の有効期間', '3年', f'p.{P("登録の有効期間は３年")}'],
     ['登録記号の文字の高さ', '25kg以上：25mm以上\n25kg未満：3mm以上', f'p.{P("25kg 以上の機体は 25mm")}'],
     ['機体認証の有効期間', '第一種1年・第二種3年', f'p.{P("第一種は１年、第二種は３年")}'],
     ['技能証明の有効期間', '一等・二等とも3年', f'p.{P("一等及び二等ともに３年")}'],
     ['技能証明の更新申請', '満了日の6月前〜1月前', f'p.{P("が満了する日の６月前から")}'],
     ['更新講習', '更新申請の日以前3月以内に修了', f'p.{P("申請をする日以前３月以内")}'],
     ['技能証明の申請', '16歳未満は不可', f'p.{P("１６歳に満たない者")}'],
     ['拒否・取消し後', '拒否：1年以内／取消し：2年以内は申請不可', f'p.{P("取り消された日から２年以内")}'],
     ['飛行禁止空域の高さ', '地表・水面から150m以上', f'p.{P("１５０メートル以上の高さ")}'],
     ['人・物件との距離', '30m以上を保つ', f'p.{P("30 メートル未満での飛行")}'],
     ['催し場所上空', '風速5m/s以上で飛行中止', f'p.{P("風速 5m/s")}'],
     ['係留の例外', '30m以下の十分な強度の紐等', f'p.{P("３０メートル以下")}'],
     ['物件投下（補助者なし）', '高度は原則1m以内', f'p.{P("原則 1m 以内")}'],
     ['LiPo長期保管', '充電60%を目安', f'p.{P("充電 60%を目安")}'],
     ['事故（人の死傷）', '重傷以上が対象', f'p.{P("重傷以上を対象")}'],
   ]}},
  {'id': 'refAcc', 'jump': '事故・重大インシデント', 'title': '事故と重大インシデント',
   'lead': f'どちらも国土交通大臣への報告が必要。事故はその場で飛行中止と危険防止の措置も（教則3.1.2 p.{P("重傷以上を対象")}）。',
   'table': {'headers': ['', {'text': '事故', 'class': 'warm'}, {'text': '重大インシデント', 'class': 'cool'}], 'rows': [
     ['人', '重傷以上の死傷', '重傷に至らない負傷'],
     ['物', '第三者の物件の損壊（規模・金額を問わない）', '—'],
     ['航空機', '衝突又は接触（どちらかに損傷）', '衝突又は接触のおそれ'],
     ['機体', '—', '制御不能、発火（飛行中に限る）'],
     ['覚え方', '「重傷・損壊・接触」', '「軽いケガ・ニアミス・制御不能・飛行中の発火」']]}},
  {'id': 'refPen', 'jump': '罰則', 'title': '主な罰則（航空法）',
   'lead': f'教則3.1.2の罰則表から（p.{P("飛行前の確認をせずに飛行させたとき")}）。',
   'table': {'headers': ['違反', '罰則'], 'rows': [
     ['事故時に危険防止の措置を講じない', '2年以下の懲役又は100万円以下の罰金'],
     ['未登録の機体を飛行', '1年以下の懲役又は50万円以下の罰金'],
     ['アルコール・薬物の影響下で飛行', '1年以下の懲役又は30万円以下の罰金'],
     ['登録記号の表示・リモートIDなし／飛行の区域・方法の違反／飛行前の確認なし／衝突防止なし／迷惑飛行／使用の条件を超えた特定飛行 など', '50万円以下の罰金'],
     ['飛行計画を通報せずに特定飛行／事故の報告をしない・虚偽 など', '30万円以下の罰金'],
     ['技能証明書の不携帯／飛行日誌を備えない・記載しない', '10万円以下の罰金']]},
   'note': '2025年6月の刑法改正で、法令上の「懲役」は「拘禁刑」になりました（教則第5版の表記は「懲役」）。'},
 ],
 'note': '細かな条件や最新の運用は、教則と国土交通省の案内で確認してください。',
}

APP_CONFIG = {
 'title': '二等無人航空機操縦士 学科 問題集',
 'pwTitle': '二等無人航空機操縦士 学科 問題集',
 'pageTitle': '二等無人航空機操縦士 学科 問題集（テスト版）',
 'testBadge': 'テスト版',
 'versionLabel': 'v1.0（旧アプリ v12.8 の221問を移植）',
 'changelogTitle': 'このアプリについて',
 'changelog': '以前の二等学科アプリ（v12.8・221問）の問題・選択肢・正解をそのまま、緑の安全管理士アプリと同じ型に載せ替えました。解説には教則第5版の章・ページと、関係する航空法の条文を入れています。',
 'storageKeys': {'quiz': 'drone_quiz_v1', 'pwOk': 'drone_pw_ok', 'introClosed': 'drone_intro_closed'},
 'passwordHash': '',
 'examCount': 50,
 'examTimeMin': 30,
 'passPct': 80,
 'examNote': '本番の二等学科試験は三肢択一・50問・30分。合格の目安は正答率80%です。',
 'showPrintedPage': True,
 'showIntro': True,
 'introTitle': 'はじめに',
 'introItems': [
   '二等無人航空機操縦士の学科試験向けの問題集です（全221問・三択）。問題と答えの根拠は、国土交通省「無人航空機の飛行の安全に関する教則（第5版）」です。',
   '答えると、解説・ポイント（覚え方）・根拠（教則の章とページ、関係する航空法の条文）が出ます。答える前にはヒントや印は出ません。',
   '模擬試験は本番と同じ50問。経過時間と合格目安（80%）が分かります。解説は採点後にまとめて見られます。',
   '途中でやめても大丈夫。「中断して保存」かホームに戻ると、次に開いたとき「続きから再開」できます。',
   '解いた記録や途中保存は、このスマホのブラウザの中だけに保存されます。ほかの人や作った人には見えません（サーバーには送られません）。',
   '別のスマホや別のブラウザには引き継がれません。ブラウザの履歴・サイトデータを消すと記録も消えます。',
   'ホーム画面に追加すると、アプリのようにすぐ開けます（ブラウザのメニュー→「ホーム画面に追加」）。',
 ],
 'showGallery': False,
 'galleryTitle': '📷 写真で学ぼう', 'galleryHomeLead': '', 'galleryLead': '',
 'creditsLead': 'このアプリには写真を入れていません。',
 'footerNote': '',
 'refTable': refTable,
}

def js(v):
    return json.dumps(v, ensure_ascii=False, indent=1)

data_js = (
 'const APP_CONFIG = ' + js(APP_CONFIG) + ';\n\n'
 '/* 図は使っていないが、エンジン互換のため残す */\n'
 'function demoSvg(label, bg, fg){\n  const svg=\'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="420"><rect width="640" height="420" fill="\'+bg+\'"/><text x="320" y="220" text-anchor="middle" font-size="36" font-family="sans-serif" fill="\'+fg+\'">\'+label+\'</text></svg>\';\n  return \'data:image/svg+xml;charset=utf-8,\'+encodeURIComponent(svg);\n}\n\n'
 '/* ============================================================\n'
 ' * ===== 差し替えエリア：問題（QUESTIONS） =====\n'
 ' * 二等無人航空機操縦士 学科 221問（旧アプリ v12.8 から移植。問題文・選択肢・正解は変更なし）。三択なので choices は a〜c。\n'
 ' * code = 旧アプリの問題コード、section = 教則の節（記録用。エンジンは使わない）。\n'
 ' * ============================================================ */\n'
 'const QUESTIONS = ' + js(questions) + ';\n\n'
 '/* ===== 差し替えエリア：選択肢の見分け方（CMP） ===== */\n'
 'const CMP = ' + js(CMP) + ';\n\n'
 '/* ===== 差し替えエリア：写真（このアプリでは写真なし） ===== */\n'
 'const PHOTOS = {};\nconst QPH = {};\nconst PH_TOPICS = [];\n\n'
)

h = TPL.read_text()
def rep(old, new, count=1):
    global h
    n = h.count(old)
    if n != count:
        raise SystemExit(f'replace count {n}!={count}: {old[:80]}')
    h = h.replace(old, new)

start = h.index('const APP_CONFIG = {')
end = h.index('/* ============================================================\n * ===== エンジン')
h = h[:start] + data_js + h[end:]

# テーマ色（空色）
for a, b in [('--accent:#2e7d32', '--accent:#1565c0'), ('--accent-dark:#1b5e20', '--accent-dark:#0d47a1'),
             ('--accent-bar:#43a047', '--accent-bar:#1e88e5'), ('--accent-bg:#e8f5e9', '--accent-bg:#e3f2fd'),
             ('--accent-border:#c8e6c9', '--accent-border:#bbdefb')]:
    rep(a, b)
h = re.sub(r'--accent-soft:#[0-9a-f]+', '--accent-soft:#f1f7fd', h, count=1)
h = re.sub(r'--accent-why:#[0-9a-f]+', '--accent-why:#0d47a1', h, count=1)
h = re.sub(r'--page-bg:#[0-9a-f]+', '--page-bg:#eef3f9', h, count=1)
h = re.sub(r'--page-photo-bg:#[0-9a-f]+', '--page-photo-bg:#f1f5fa', h, count=1)
h = re.sub(r'--cmp-bg:#[0-9a-f]+', '--cmp-bg:#f4f8fd', h, count=1)
rep('<meta name="theme-color" content="#2e7d32">', '<meta name="theme-color" content="#1565c0">')
rep('border-left:4px solid #81c784;padding:10px', 'border-left:4px solid #64b5f6;padding:10px')
rep('.mast-lab{background:var(--accent-bg);border-color:#a5d6a7}', '.mast-lab{background:var(--accent-bg);border-color:#90caf9}')
rep('<title>サンプル資格（防災・安全の基礎） 問題集 復習アプリ（テスト版）</title>', '<title>二等無人航空機操縦士 学科 問題集（テスト版）</title>')
rep('<h1 id="pwtitle">サンプル資格 復習アプリ<span class="test-badge">テスト版</span></h1>', '<h1 id="pwtitle">二等無人航空機操縦士 学科 問題集<span class="test-badge">テスト版</span></h1>')
rep('<h1 id="htitle">サンプル資格（防災・安全の基礎） 問題集 <span class="test-badge">テスト版</span></h1>', '<h1 id="htitle">二等無人航空機操縦士 学科 問題集 <span class="test-badge">テスト版</span></h1>')
rep('pwKey: "quiz_app_template_pw_ok"', 'pwKey: "drone_pw_ok"')

# エンジン：三択に対応（選択肢のキーを問題ごとに取る）
rep("var LET=['a','b','c','d'];", "var LET=['a','b','c','d'];\n/** その問題にある選択肢キー（三択なら a〜c）。 */\nfunction keysOf(q){return LET.filter(k=>q&&q.choices&&q.choices[k]!=null);}")
rep("const order=(it.order&&it.order.length)?it.order.slice():LET.slice();", "const order=(it.order&&it.order.length)?it.order.slice():keysOf(q);", 2)
rep("order:store.shuffleChoices?shuffle(LET):LET.slice()", "order:store.shuffleChoices?shuffle(keysOf(q)):keysOf(q)")
rep("order=(order&&order.length)?order:LET.slice();", "order=(order&&order.length)?order:keysOf(q);")
rep("h+=renderQuestionReview(q,LET.slice(),null,{noPick:true});", "h+=renderQuestionReview(q,keysOf(q),null,{noPick:true});")
# エンジン：模擬試験の目安（時間・合格ライン）の表示だけ追加（判定ロジックは変えない）
rep("解説は最後にまとめて表示されます。「もう覚えた」にした問題も出ます。</p>",
    "解説は最後にまとめて表示されます。「もう覚えた」にした問題も出ます。${APP_CONFIG.examNote?'<br>'+esc(APP_CONFIG.examNote):''}</p>")
rep("e.textContent='経過時間 '+Math.floor(s/60)+'分'+String(s%60).padStart(2,'0')+'秒';",
    "e.textContent='経過時間 '+Math.floor(s/60)+'分'+String(s%60).padStart(2,'0')+'秒'+(APP_CONFIG.examTimeMin?'（目安 '+APP_CONFIG.examTimeMin+'分）':'');")
rep("正答率 ${pct}%${e.elapsed!=null?'　経過時間 '+fmtElapsed(e.elapsed):''}</div>`;",
    "正答率 ${pct}%${e.elapsed!=null?'　経過時間 '+fmtElapsed(e.elapsed):''}</div>${examGuideHtml(e)}`;")
rep("function fmtElapsed(ms){",
    "/** 模擬試験の目安（合格目安と制限時間の目安）。表示だけで、記録や採点は変えない。 */\n"
    "function examGuideHtml(e){\n  const P=APP_CONFIG.passPct,T=APP_CONFIG.examTimeMin;if(!P&&!T)return '';\n"
    "  const n=e.total||0,need=Math.ceil(n*(P||0)/100);let s='';\n"
    "  if(P&&n){s+=e.score>=need?`合格目安 ${P}%（${need}問）に到達 ✓`:`合格目安 ${P}%（${need}問）まで あと${need-e.score}問`;}\n"
    "  if(T&&e.elapsed!=null){const over=e.elapsed>T*60000;s+=(s?'　':'')+(over?`時間の目安 ${T}分を超えました`:`時間の目安 ${T}分以内`);}\n"
    "  return `<div class=\"small exam-guide\" style=\"text-align:center;margin-top:4px\">${esc(s)}</div>`;\n}\n"
    "function fmtElapsed(ms){")

# エンジン：写真が1枚も無い比較カードでは「写真なし」枠と写真の注記を出さない
rep("const by={};L.forEach(c=>by[c.c]=c);", "const by={};L.forEach(c=>by[c.c]=c);const hasPh=L.some(c=>cmpPhoto(c.p));")
rep(":`<div class=\"cmp-nop\">写真なし</div>`)", ":(hasPh?`<div class=\"cmp-nop\">写真なし</div>`:''))")
rep('<p class="cmp-note">写真をタップすると大きく見られます。日本の写真が見つからないものだけ、外国の写真を使い「撮影：国名」を書いています。</p></div>`;',
    '${hasPh?\'<p class="cmp-note">写真をタップすると大きく見られます。日本の写真が見つからないものだけ、外国の写真を使い「撮影：国名」を書いています。</p>\':\'\'}</div>`;')
rep('毎回 a/b/c/d の位置が入れ替わり', '毎回 選択肢（a/b/c）の位置が入れ替わり')
(ROOT / 'index.html').write_text(h)
json.dump({'questions': len(questions), 'chapters': counters, **stats, 'cmp': len(CMP)}, sys.stdout, ensure_ascii=False)
print()
