#!/usr/bin/env python3
"""390x844 Playwright check of drone_study/index.html."""
import json, random, re, sys
from playwright.sync_api import sync_playwright
ROOT='/workspace/drone_study'; SH=ROOT+'/shots/'
old=json.load(open('/workspace/drone_study/tools/old_extract.json'))['kyosokuDatabase']
OLDC={q['code']:q['options'][q['answer']] for q in old}
errs=[]; results={}
def ok(name,cond,info=''):
    results[name]=bool(cond)
    print(('PASS ' if cond else 'FAIL ')+name+(' '+str(info) if info else ''))
random.seed(7)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True)
    pg=ctx.new_page()
    pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.on('dialog',lambda d: d.accept())
    pg.goto('file://'+ROOT+'/index.html'); pg.wait_for_timeout(400)
    def overflow(tag):
        w=pg.evaluate('[document.documentElement.scrollWidth,document.documentElement.clientWidth]')
        ok('no-overflow '+tag, w[0]<=w[1], w)
    def shot(n,full=True): pg.screenshot(path=SH+n,full_page=full)
    ok('title', pg.title()=='二等無人航空機操縦士 学科 問題集（テスト版）', pg.title())
    ok('question count', pg.evaluate('QUESTIONS.length')==221)
    ok('chapters', pg.evaluate('CHAPTERS.map(c=>c.no+":"+c.count).join(",")')=='2:24,3:86,4:49,5:30,6:32', pg.evaluate('CHAPTERS.map(c=>c.no+":"+c.count).join(",")'))
    ok('intro visible', pg.locator('#introBox').count()==1)
    ok('no gallery card', '写真で学ぼう' not in pg.inner_text('#app'))
    shot('01_home.png'); pg.screenshot(path=SH+'01_home_top.png'); overflow('home')
    # ---- practice
    pg.evaluate('startPractice()'); pg.wait_for_timeout(200)
    pre=pg.evaluate('''()=>{const a=document.getElementById('app');return {u:a.querySelectorAll('.qtext u,.qtext b,.qtext mark,.choice u,.choice b,.choice mark').length,hint:a.querySelectorAll('.hint-box,.expl,.cmp').length,n:a.querySelectorAll('button.choice').length}}''')
    ok('pre-answer: no markers/hint/expl', pre['u']==0 and pre['hint']==0, pre); ok('3 choices shown', pre['n']==3, pre)
    shot('02_question.png'); overflow('question')
    def cur(): return pg.evaluate('(()=>{const it=S.list[S.i];return {id:it.q.id,code:it.q.code,ans:it.q.answer,order:it.order,choices:it.q.choices}})()')
    def pick(k): pg.evaluate(f"pick('{k}')"); pg.wait_for_timeout(120)
    def check_answered(c, label):
        d=pg.evaluate('''()=>{const a=document.getElementById('app');const cb=a.querySelector('button.choice.correct');return {corr:cb?cb.innerText:'',expl:[...a.querySelectorAll('.expl')].map(e=>e.innerText).join('\\n'),hint:!!a.querySelector('.hint-box')}}''')
        txt=OLDC[c['code']]
        good = d['corr'].split('\n')[-1].strip()==txt and ('答え：「'+txt+'」') in d['expl'] and '【根拠】' in d['expl'] and d['hint']
        ok(label+' '+c['id']+'('+c['code']+')', good, '' if good else d)
        return d
    c=cur(); wrong=[k for k in c['order'] if k!=c['ans']][0]; pick(wrong)
    check_answered(c,'wrong-answer explanation'); shot('03_wrong_explain.png'); overflow('wrong')
    pg.evaluate('move(1)'); c=cur(); pick(c['ans']); check_answered(c,'correct-answer')
    ok('flag/master toggles', pg.locator('#flagBox').count()==1 and pg.locator('#masterBox').count()==1)
    pg.click('#flagReview'); shot('04_correct_toggles.png'); flagged=c['id']
    pg.evaluate('move(1)'); c=cur(); pick(c['ans']); pg.click('#flagMastered'); mastered=c['id']
    ok('flag+master stored', pg.evaluate(f"!!store.flagged['{flagged}'] && !!store.mastered['{mastered}']"))
    # spot-check 10 more random answers (mix of right/wrong)
    for i in range(10):
        pg.evaluate('move(1)'); c=cur(); k=c['ans'] if random.random()<0.6 else [x for x in c['order'] if x!=c['ans']][0]
        pick(k); check_answered(c,'spot %d'%(i+1))
    # CMP card (category question) via 「この問題を解く」
    cmp_id=pg.evaluate("QUESTIONS.find(q=>q.code==='V2Q0216').id")
    pg.evaluate(f"startMissedOne('{cmp_id}')"); pg.wait_for_timeout(200)
    c=cur(); ok('pre-answer no cmp', pg.locator('.cmp').count()==0); pick([x for x in c['order'] if x!=c['ans']][0])
    check_answered(c,'cmp question'); ok('cmp shown after answer', pg.locator('.cmp-card').count()==3)
    okcard=pg.evaluate("[...document.querySelectorAll('.cmp-card.ok .cmp-n')].map(e=>e.innerText).join()")
    ok('cmp ✓正解 on right card', okcard==OLDC['V2Q0216'], okcard)
    shot('05_cmp_card.png'); pg.evaluate("document.querySelector('.cmp').scrollIntoView()"); pg.screenshot(path=SH+'05_cmp_card_view.png'); overflow('cmp')
    # law link question
    lid=pg.evaluate("QUESTIONS.find(q=>q.code==='V2Q0212').id"); pg.evaluate(f"startMissedOne('{lid}')"); pg.wait_for_timeout(150)
    c=cur(); pick(c['ans']); href=pg.evaluate("[...document.querySelectorAll('.expl a')].map(a=>a.href).join()")
    ok('e-Gov link rendered', 'laws.e-gov.go.jp/law/327AC0000000231' in href, href); shot('06_law_link.png')
    # ---- home / manage / history
    pg.evaluate('goHome(true)'); pg.wait_for_timeout(200)
    pg.click('#btnManage'); pg.wait_for_timeout(200)
    ok('manage lists mastered', mastered in pg.inner_text('#app')); shot('07_manage.png'); overflow('manage')
    hist=pg.locator('[onclick^="showHistDetail"]')
    ok('history entries', hist.count()>0, hist.count())
    if hist.count(): hist.first.click(); pg.wait_for_timeout(200); ok('history detail has 解説', '【根拠】' in pg.inner_text('#app')); shot('08_history_detail.png'); overflow('histdetail')
    # ---- exam
    pg.evaluate('goHome(true)'); pg.wait_for_timeout(150)
    pg.evaluate('startExam()'); pg.wait_for_timeout(200)
    ok('exam 50', pg.evaluate('S.list.length')==50)
    pre=pg.evaluate('''()=>{const a=document.getElementById('app');return {m:a.querySelectorAll('.qtext u,.qtext b,.qtext mark,.choice u,.choice b,.choice mark').length,h:a.querySelectorAll('.hint-box,.expl,.cmp').length,tm:(document.getElementById('tm')||{}).textContent||''}}''')
    ok('exam pre-grade no spoilers', pre['m']==0 and pre['h']==0, pre); ok('exam timer shows 目安30分','目安 30分' in pre['tm'], pre['tm'])
    shot('09_exam_question.png'); overflow('exam')
    for i in range(50):
        c=cur(); k=c['ans'] if i<41 else [x for x in c['order'] if x!=c['ans']][0]
        pick(k)
        hb=pg.locator('.hint-box,.expl').count()
        if hb: ok('exam no expl after pick',False,i)
        if i<49: pg.evaluate('move(1)')
    pg.evaluate('finish()'); pg.wait_for_timeout(300)
    t=pg.inner_text('#app'); ok('exam graded 41/50', '41 / 50' in t); ok('pass guide shown', '合格目安 80%（40問）に到達' in t)
    pg.screenshot(path=SH+'10_exam_result.png'); shot('10_exam_result_full.png'); overflow('examresult')
    pg.evaluate('goHome(true)'); pg.wait_for_timeout(150)
    pg.locator('[onclick^="showExamDetail"]').first.click(); pg.wait_for_timeout(200)
    t=pg.inner_text('#app'); n_ng=pg.locator('details.exam-q.ng').count()
    ok('exam history detail (score + 9 wrong listed)', '41 / 50' in t and n_ng==9, n_ng)
    pg.screenshot(path=SH+'11_exam_history_detail.png')
    pg.locator('details.exam-q.ng summary').first.click(); pg.wait_for_timeout(200)
    det=pg.locator('details.exam-q.ng').first
    ok('exam detail wrong item shows 解説/根拠/hint', '【根拠】' in det.inner_text() and det.locator('.hint-box').count()==1)
    det.scroll_into_view_if_needed(); pg.evaluate("document.querySelector('details.exam-q.ng').scrollIntoView()")
    pg.screenshot(path=SH+'12_exam_wrong_explain.png'); overflow('examdetail')
    # ---- analysis / ref table
    pg.evaluate('goHome(true)'); pg.wait_for_timeout(150); pg.click('#btnAnalysis'); pg.wait_for_timeout(200)
    shot('13_analysis.png'); pg.screenshot(path=SH+'13_analysis_top.png'); overflow('analysis'); ok('analysis chapters', '運航上のリスク管理' in pg.inner_text('#app'))
    pg.evaluate('goHome(true)'); pg.wait_for_timeout(150); pg.click('#btnRefTable'); pg.wait_for_timeout(200)
    shot('14_reftable.png'); pg.screenshot(path=SH+'14_reftable_top.png'); overflow('reftable'); t=pg.inner_text('#app'); ok('reftable sections', all(s in t for s in ['カテゴリーⅡB','特定飛行','覚えたい数字','重大インシデント','罰則']))
    # resume after reload
    pg.evaluate('goHome(true)'); pg.evaluate('startPractice()'); c=cur(); pick(c['ans']); pg.evaluate('goHome(true)')
    pg.reload(); pg.wait_for_timeout(300); ok('resume box after reload', pg.locator('#resumeBox').count()==1)
    ok('storage key', pg.evaluate("localStorage.getItem('drone_quiz_v1')!==null"))
    # broken images
    ok('no <img> broken', pg.evaluate("[...document.images].filter(i=>!i.complete||!i.naturalWidth).length")==0)
    b.close()
ok('console errors 0', not errs, errs[:5])
fails=[k for k,v in results.items() if not v]
print('TOTAL',len(results),'FAIL',len(fails),fails)
