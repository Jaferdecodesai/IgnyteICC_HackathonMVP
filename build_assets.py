"""Build the five-slide PDF and one-page summary from editable local source."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader, simpleSplit

ROOT = Path(__file__).resolve().parent
FONTS = Path('/Users/user/.codex/skills/canvas-design/canvas-fonts')
for name, file in [('Serif','InstrumentSerif-Regular.ttf'),('SerifItalic','InstrumentSerif-Italic.ttf'),('Sans','InstrumentSans-Regular.ttf'),('SansBold','InstrumentSans-Bold.ttf'),('Mono','GeistMono-Regular.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(FONTS/file)))

W, H = 1280, 720
BONE='#F8F7F2'; INK='#213E34'; DARK='#19382E'; MUTED='#66746B'; SAGE='#D9E4D7'; GOLD='#D4B870'; LINE='#DDE2D9'; WHITE='#FFFFFF'; LIGHT='#EEF1EA'
def fill(c,color): c.setFillColor(HexColor(color))
def stroke(c,color): c.setStrokeColor(HexColor(color))
def rect(c,x,y,w,h,color,r=0):
    fill(c,color);c.roundRect(x,y,w,h,r,stroke=0,fill=1) if r else c.rect(x,y,w,h,stroke=0,fill=1)
def text(c,x,y,value,size=18,font='Sans',color=INK):
    fill(c,color);c.setFont(font,size);c.drawString(x,y,value)
def multiline(c,x,y,value,width,size=18,leading=None,font='Sans',color=INK,maxlines=None):
    leading=leading or size*1.38
    lines=[]
    for para in value.split('\n'):
        lines.extend(simpleSplit(para,font,size,width) if para else [''])
    if maxlines: lines=lines[:maxlines]
    for n,line in enumerate(lines):text(c,x,y-n*leading,line,size,font,color)
    return y-len(lines)*leading
def label(c,x,y,value,color=MUTED):text(c,x,y,value.upper(),12,'Mono',color)
def divider(c,x,y,w):stroke(c,LINE);c.setLineWidth(1);c.line(x,y,x+w,y)
def field(c,cx,cy,scale=1):
    stroke(c,'#557465');c.setLineWidth(1)
    for r in (82,112,145):c.circle(cx,cy,r*scale,stroke=1,fill=0)
    c.setDash(3,6);c.circle(cx,cy,112*scale,stroke=1,fill=0);c.setDash()
    c.line(cx-145*scale,cy,cx+145*scale,cy);c.line(cx,cy-145*scale,cx,cy+145*scale)
    rect(c,cx-7*scale,cy-26*scale,14*scale,52*scale,GOLD,3)
    for dx,dy,r in ((110,90,7),(-105,96,5),(-126,-68,5),(112,-90,5)):
        stroke(c,GOLD if r==7 else '#9DB49B');c.line(cx,cy,cx+dx*scale,cy+dy*scale)
        fill(c,GOLD if r==7 else '#9DB49B');c.circle(cx+dx*scale,cy+dy*scale,r*scale,stroke=0,fill=1)
def image_box(c,path,x,y,w,h):
    from PIL import Image
    im=Image.open(path)
    iw,ih=im.size
    scale=max(w/iw,h/ih)
    dw,dh=iw*scale,ih*scale
    c.saveState();p=c.beginPath();p.roundRect(x,y,w,h,14);c.clipPath(p,stroke=0)
    c.drawImage(ImageReader(im),x+(w-dw)/2,y+(h-dh)/2,dw,dh,mask='auto')
    c.restoreState();stroke(c,LINE);c.roundRect(x,y,w,h,14,stroke=1,fill=0)
def page(c,n,section,dark=False):
    rect(c,0,0,W,H,DARK if dark else BONE)
    ink=BONE if dark else INK
    label(c,64,674,'BOUNDARY  /  ICC × IGNYTE CONCEPT',GOLD if dark else MUTED)
    label(c,1025,674,section,GOLD if dark else MUTED)
    stroke(c,'#4E6657' if dark else LINE);c.line(64,650,1216,650)
    text(c,64,36,'JAFER MOHAMMED  ·  SUMAIYYA SULAIMAN',11,'Mono',ink)
    label(c,1160,36,f'0{n} / 05',GOLD if dark else MUTED)
def footer_team(c):
    # Team appears in the common page footer; no unsupported roles are assigned.
    pass

def build_pitch():
    c=canvas.Canvas(str(ROOT/'Boundary-Pitch.pdf'),pagesize=(W,H),pageCompression=1,invariant=1)
    c.setTitle('Boundary | ICC x Ignyte Prototype Track')

    # 1 — promise and compact summary
    page(c,1,'VISION',True)
    label(c,64,590,'01 / THE OPPORTUNITY',GOLD)
    multiline(c,64,506,'A great performance\nshould never be the end\nof the story.',640,58,61,'Serif',BONE)
    multiline(c,67,257,'Boundary finds overlooked women’s cricket performances and helps editors turn verified match facts into permission-led stories that new fans can discover.',580,21,30,'Sans',BONE)
    rect(c,64,96,510,72,'#315343',10)
    label(c,84,142,'THE DISTINCTIVE LOOP',GOLD)
    text(c,84,115,'Coverage gap  →  consent  →  story  →  fan action',16,'Sans',BONE)
    field(c,1002,361,1.22)
    text(c,877,113,'A working, fully local prototype',16,'Sans',BONE)
    c.showPage()

    # 2 — problem and market boundary
    page(c,2,'WHY NOW')
    label(c,64,594,'02 / PROBLEM')
    multiline(c,64,530,'Attention can miss the performance.',1010,48,52,'Serif',INK)
    multiline(c,64,475,'Editorial time is scarce. Existing AI and media tools help create or distribute content; the decision of whose performance deserves a story still needs a transparent, athlete-centred workflow.',1080,20,28,'Sans',MUTED)
    cards=[
      ('01','DISCOVER','Compare an illustrative performance share with owned-channel exposure; surface candidates for human review.'),
      ('02','RESPECT','Require athlete permission, show every source, and withdraw local stories when permission changes.'),
      ('03','CONNECT','Publish only to a controlled fan preview and record follow, learn and watch-interest actions.'),
    ]
    for j,(num,title,body) in enumerate(cards):
        x=64+j*390;rect(c,x,174,366,222,WHITE,14)
        label(c,x+24,365,num,GOLD);text(c,x+24,316,title,23,'SansBold',INK)
        multiline(c,x+24,274,body,313,17,24,'Sans',MUTED)
    divider(c,64,137,1152)
    text(c,64,111,'ICC already has fan tools and creators. Boundary helps editors decide whose story is told, with permission.',17,'Sans',INK)
    text(c,64,77,'SOURCE  ICC, 9 Jun 2026 — women’s-event digital engagement programme',11,'Mono',MUTED)
    c.linkURL('https://www.icc-cricket.com/media-releases/icc-set-to-deliver-biggest-women-s-sporting-event-in-global-digital-engagement',(64,69,745,89),relative=0)
    footer_team(c);c.showPage()

    # 3 — actual product
    page(c,3,'PROTOTYPE')
    label(c,64,594,'03 / WORKING FLOW')
    text(c,64,533,'From scorecard to someone who cares.',46,'Serif',INK)
    text(c,64,491,'A real browser workflow, using fictional match and audience data.',19,'Sans',MUTED)
    image_box(c,ROOT/'evidence/01-coverage.jpg',64,155,708,302)
    for j,(num,title,body) in enumerate([
      ('01','Rank for discovery','Adjust the coverage weight; consent-off athletes remain ineligible.'),
      ('02','Make a grounded draft','Local English, Arabic and Hindi templates insert exact source numbers.'),
      ('03','Approve or withdraw','Editor approval controls the fan preview; revocation removes it.'),
    ]):
        y=407-j*113
        rect(c,801,y-65,413,100,WHITE,10)
        label(c,820,y+7,num,GOLD);text(c,868,y+5,title,18,'SansBold',INK)
        multiline(c,868,y-19,body,325,14,18,'Sans',MUTED)
    text(c,65,111,'Run locally: Python + SQLite + vanilla JavaScript  ·  No model key or ICC data feed',15,'Sans',INK)
    footer_team(c);c.showPage()

    # 4 — proof, technical feasibility and actual boundaries
    page(c,4,'EVIDENCE')
    label(c,64,594,'04 / EXECUTION')
    text(c,64,535,'The safeguards are part of the product.',45,'Serif',INK)
    image_box(c,ROOT/'evidence/03-approved.jpg',64,231,548,258)
    image_box(c,ROOT/'evidence/04-fan.jpg',636,231,578,258)
    for x,heading,body in [(64,'SOURCE TRACE','Draft carries scorecard ID and inserted facts.'),(456,'HUMAN REVIEW','Approval is required for local fan preview.'),(848,'REVOCATION','Permission withdrawal blocks approval and removes previews.')]:
        rect(c,x,117,366,86,WHITE,9);label(c,x+15,176,heading,GOLD);multiline(c,x+15,149,body,336,14,18,'Sans',INK)
    text(c,64,88,'Implemented: 8 workflow tests; browser checked desktop, mobile, Arabic RTL and takedown.',15,'Sans',MUTED)
    text(c,64,65,'Proposed ICC path: licensed scorecards → grounded AI draft → claim checks → editor approval.',14,'Sans',INK)
    footer_team(c);c.showPage()

    # 5 — evaluation / ask
    page(c,5,'PILOT ASK')
    label(c,64,594,'05 / IMPACT PLAN')
    multiline(c,64,531,'Measure whether discovery\nbecomes opportunity.',890,50,53,'Serif',INK)
    rect(c,64,292,711,114,LIGHT,12)
    label(c,83,377,'PROPOSED FOUR-WEEK PILOT',GOLD)
    multiline(c,83,349,'One women’s tournament · opted-in adult athletes · two editors · owned-channel analytics. Start in shadow mode, then compare with a defined baseline.',665,17,24,'Sans',INK)
    for j,(metric,desc) in enumerate([
      ('COVERAGE','Share of eligible athletes receiving meaningful exposure'),
      ('ENGAGEMENT','Qualified fan actions per comparable impression'),
      ('EFFICIENCY','Editor time per approved, accurate story'),
    ]):
        x=64+j*390;rect(c,x,158,366,109,WHITE,10);label(c,x+17,236,metric,GOLD);multiline(c,x+17,208,desc,326,15,21,'Sans',INK)
    text(c,64,116,'Ask: a partner to co-design consent, data access and evaluation criteria.',21,'SansBold',INK)
    text(c,64,90,'Text-first and multilingual; produce only selected drafts to control compute and bandwidth.',15,'Sans',MUTED)
    text(c,64,68,'No secured pilot, measured uplift, model integration or ICC endorsement is claimed.',14,'Sans',MUTED)
    footer_team(c);c.showPage();c.save()

def build_summary():
    sw,sh=595,842
    c=canvas.Canvas(str(ROOT/'Boundary-Summary.pdf'),pagesize=(sw,sh),pageCompression=1,invariant=1)
    c.setTitle('Boundary | One-page solution summary')
    rect(c,0,0,sw,sh,BONE);rect(c,0,670,sw,172,DARK)
    label(c,40,807,'ICC × IGNYTE  /  PROTOTYPE TRACK',GOLD)
    text(c,40,744,'Boundary',56,'Serif',BONE)
    multiline(c,40,706,'A fairer route from performance to audience.',500,18,23,'Sans',BONE)
    sections=[
      ('THE PROBLEM','Strong women’s cricket performances can be missed when editorial attention follows existing exposure. More content alone does not give athletes control or show whether discovery leads to fan connection.'),
      ('THE SOLUTION','Boundary is a consent-gated editorial desk. A transparent heuristic flags potential coverage gaps; editors inspect source facts, create an English, Arabic or Hindi draft, approve it for a local fan preview and view recorded fan-intent actions. A proposed production AI would draft only from authorized records and run claim checks before human review.'),
      ('WHAT RUNS TODAY','A loopback Python/SQLite/browser prototype with six fictional athletes, weight-adjusted ranking, local versioned templates, source IDs, approval, revocation, fan-action events, JSON evidence export and synthetic-data import. No live AI, publishing or ICC feed.'),
      ('PROPOSED IMPACT TEST','Co-design a four-week opted-in pilot. Compare the share of eligible athletes receiving meaningful exposure and qualified fan actions per impression, while checking accuracy, withdrawal response, editorial effort and subgroup outcomes. No results are claimed.'),
    ]
    y=632
    for title,body in sections:
        label(c,40,y,title,GOLD);y-=26
        y=multiline(c,40,y,body,515,12.5,18,'Sans',INK)-25
    divider(c,40,105,515)
    text(c,40,82,'Team  Jafer Mohammed · Sumaiyya Sulaiman',12,'SansBold',INK)
    text(c,40,60,'Demo and pitch are local deliverables; a judge-accessible video URL is pending.',10.7,'Sans',MUTED)
    text(c,40,35,'5 OCT 2026  ·  Sources and limitations: RESEARCH_AND_PILOT.md',9.5,'Mono',MUTED)
    c.showPage();c.save()

def build_walkthrough():
    """Eight visual chapters for the narrated MP4; not a live screen recording."""
    c=canvas.Canvas(str(ROOT/'Boundary-Walkthrough-Frames.pdf'),pagesize=(W,H),pageCompression=1,invariant=1)
    c.setTitle('Boundary | Demo walkthrough frames')
    rect(c,0,0,W,H,DARK)
    label(c,64,650,'BOUNDARY  /  A WORKING LOCAL PROTOTYPE',GOLD)
    multiline(c,64,520,'Make the\nperformance seen.',670,73,72,'Serif',BONE)
    multiline(c,66,277,'From an overlooked scorecard to a source-linked story and an intentional fan action.',580,23,32,'Sans',BONE)
    field(c,1010,350,1.2)
    label(c,64,85,'ICC × IGNYTE  ·  PROTOTYPE TRACK  ·  FICTIONAL DATA',GOLD)
    c.showPage()

    chapters=[
        ('01  /  DISCOVER','Find the story','A transparent score highlights an exposure gap. An editor adjusts the balance and chooses who merits review.','01-coverage.jpg'),
        ('02  /  VERIFY','Keep the facts attached','Numeric facts flow from a fictional scorecard into a local language template. The source ID is available to inspect.','02-studio.jpg'),
        ('03  /  APPROVE','The editor has the final say','Only an approved story with current permission can enter the fan preview.','03-approved.jpg'),
        ('04  /  CONNECT','Give fans a next step','The reader can register follow, learn or watch interest. No real account or subscription is created.','04-fan.jpg'),
        ('05  /  MEASURE','Count what happened','The impact view shows actual local click events. They are not distinct fans or proof of growth.','05-impact.jpg'),
        ('06  /  WITHDRAW','Permission can change','Revocation removes the approved story from fan view and blocks any further approval.','07-withdrawn.jpg'),
    ]
    for index,(chapter,title,body,photo) in enumerate(chapters,2):
        rect(c,0,0,W,H,BONE)
        label(c,56,651,'BOUNDARY  /  DEMO WALKTHROUGH')
        label(c,1136,651,f'{index:02d} / 08')
        divider(c,56,627,1168)
        label(c,56,559,chapter,GOLD)
        multiline(c,56,488,title,345,47,50,'Serif',INK)
        multiline(c,56,333,body,325,20,29,'Sans',MUTED)
        rect(c,56,107,326,84,LIGHT,9)
        label(c,74,165,'PROTOTYPE SCOPE',GOLD)
        multiline(c,74,139,'Fully local · fictional athletes · editor controlled',285,15,19,'Sans',INK)
        image_box(c,ROOT/'evidence'/photo,418,83,798,504)
        c.showPage()
    rect(c,0,0,W,H,DARK)
    label(c,64,650,'BOUNDARY  /  PROPOSED PILOT',GOLD)
    label(c,1125,650,'08 / 08',GOLD)
    multiline(c,64,522,'Measure what\nactually changes.',760,67,68,'Serif',BONE)
    multiline(c,66,287,'Coverage breadth. Qualified fan actions. Editor time. Athlete permission and editorial review in every group.',660,22,32,'Sans',BONE)
    field(c,1040,363,0.9)
    text(c,64,88,'JAFER MOHAMMED  ·  SUMAIYYA SULAIMAN',15,'Mono',GOLD)
    c.showPage()
    c.save()

if __name__=='__main__':
    build_pitch();build_summary();build_walkthrough()
    print('Built Boundary-Pitch.pdf, Boundary-Summary.pdf and walkthrough frames')
