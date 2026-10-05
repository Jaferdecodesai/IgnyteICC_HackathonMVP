"""Build the five-slide PDF and one-page summary from editable source."""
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
def image_box(c,path,x,y,w,h,source_left=0,source_bottom=0):
    from PIL import Image
    im=Image.open(path)
    iw,ih=im.size
    scale=max(w/(iw*(1-source_left)),h/(ih*(1-source_bottom)))
    dw,dh=iw*scale,ih*scale
    c.saveState();p=c.beginPath();p.roundRect(x,y,w,h,14);c.clipPath(p,stroke=0)
    c.drawImage(ImageReader(im),x-source_left*dw+(w-(1-source_left)*dw)/2,y-source_bottom*dh+(h-(1-source_bottom)*dh)/2,dw,dh,mask='auto')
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

    # 1 — one clear promise
    page(c,1,'VISION',True)
    label(c,64,590,'PROTOTYPE TRACK  /  WOMEN’S SPORT VISIBILITY',GOLD)
    multiline(c,64,509,'Make more women’s\ncricket performances\nvisible.',690,58,62,'Serif',BONE)
    multiline(c,67,263,'Boundary helps editors spot performances that may be under-covered, make a factual story with athlete permission, and see whether fans respond.',580,21,30,'Sans',BONE)
    rect(c,64,91,605,82,'#315343',10)
    label(c,84,145,'THE EDITORIAL LOOP',GOLD)
    text(c,84,115,'Discover  →  check  →  approve  →  learn',19,'Sans',BONE)
    field(c,1002,361,1.22)
    text(c,873,113,'Working public prototype',18,'Sans',BONE)
    c.showPage()

    # 2 — ICC fit and clear distinction
    page(c,2,'ICC FIT')
    label(c,64,594,'THE GAP BOUNDARY ADDRESSES',GOLD)
    multiline(c,64,529,'ICC reaches fans.\nBoundary helps editors decide who gets seen.',1050,47,52,'Serif',INK)
    multiline(c,64,411,'ICC already invests in creators, multilingual coverage and fan tools. Boundary is the missing editorial decision layer for women’s cricket—not another fan chatbot or content feed.',1100,20,29,'Sans',MUTED)
    cards=[
      ('01','SPOT','Compare match performance with existing exposure. Show editors who merits a closer look.'),
      ('02','RESPECT','Check source facts and permission before a human approves a story.'),
      ('03','LEARN','Track whether a published story prompts follow, learn or watch interest.'),
    ]
    for j,(num,title,body) in enumerate(cards):
        x=64+j*390;rect(c,x,150,366,209,WHITE,14)
        label(c,x+24,327,num,GOLD);text(c,x+24,284,title,23,'SansBold',INK)
        multiline(c,x+24,243,body,313,17,24,'Sans',MUTED)
    text(c,64,106,'Built for ICC editorial teams and member bodies; adaptable to other women’s sports.',16,'Sans',INK)
    text(c,64,75,'ICC DIGITAL PROGRAMME  /  JUNE 2026',11,'Mono',MUTED)
    c.linkURL('https://www.icc-cricket.com/media-releases/icc-set-to-deliver-biggest-women-s-sporting-event-in-global-digital-engagement',(64,69,745,89),relative=0)
    footer_team(c);c.showPage()

    # 3 — actual product, framed as a workflow
    page(c,3,'PROTOTYPE')
    label(c,64,594,'TRY THE PUBLIC DEMO',GOLD)
    text(c,64,533,'Four decisions. One accountable story.',46,'Serif',INK)
    text(c,64,491,'A live browser prototype using fictional match and audience data.',19,'Sans',MUTED)
    image_box(c,ROOT/'evidence/01-coverage.jpg',64,160,708,300,source_left=.23)
    for j,(num,title,body) in enumerate([
      ('01','Find a candidate','The coverage score suggests an editor’s shortlist, not a verdict on talent.'),
      ('02','Check the draft','English, Arabic and Hindi templates use exact fictional scorecard facts.'),
      ('03','Control publication','Approval opens the fan preview; withdrawal removes the story.'),
    ]):
        y=407-j*113
        rect(c,801,y-65,413,100,WHITE,10)
        label(c,820,y+7,num,GOLD);text(c,868,y+5,title,18,'SansBold',INK)
        multiline(c,868,y-19,body,325,14,18,'Sans',MUTED)
    text(c,65,111,'boundary.aqionlabs.com/web/  ·  No ICC feed or live AI model',16,'Sans',INK)
    footer_team(c);c.showPage()

    # 4 — proof and honest limits
    page(c,4,'EVIDENCE')
    label(c,64,594,'WHAT WORKS TODAY',GOLD)
    text(c,64,535,'The checks are built into the workflow.',45,'Serif',INK)
    image_box(c,ROOT/'evidence/03-approved.jpg',64,231,548,258,source_left=.23,source_bottom=.32)
    image_box(c,ROOT/'evidence/04-fan.jpg',636,231,578,258,source_left=.23)
    for x,heading,body in [(64,'CHECKABLE FACTS','Every draft shows its source ID and match facts.'),(456,'EDITOR IN CONTROL','A human must approve before fans see a story.'),(848,'PERMISSION CAN CHANGE','Withdrawal removes a story from fan view.')]:
        rect(c,x,117,366,86,WHITE,9);label(c,x+15,176,heading,GOLD);multiline(c,x+15,149,body,336,14,18,'Sans',INK)
    text(c,64,87,'Tested: story creation, approval, withdrawal and fan actions; desktop and mobile views.',15,'Sans',MUTED)
    text(c,64,64,'Prototype limits: fictional records, simulated permission, template copy; no ICC integration or live AI.',14,'Sans',INK)
    footer_team(c);c.showPage()

    # 5 — plain-language partner request
    page(c,5,'PILOT ASK')
    label(c,64,594,'A SMALL, TESTABLE NEXT STEP',GOLD)
    multiline(c,64,528,'Let’s test Boundary with\none women’s tournament.',1000,53,56,'Serif',INK)
    text(c,64,397,'We are asking an ICC or member-body editorial partner to help define:',19,'Sans',MUTED)
    for j,(num,heading,body) in enumerate([
      ('01','THE INPUTS','Permitted scorecards, athlete permission rules and existing channel data.'),
      ('02','THE TEST','Two editors try Boundary alongside their current workflow.'),
      ('03','THE DECISION','Compare who receives coverage, fan response, story accuracy and editor time.'),
    ]):
        x=64+j*390;rect(c,x,169,366,193,WHITE,12);label(c,x+20,327,num,GOLD);text(c,x+20,286,heading,20,'SansBold',INK);multiline(c,x+20,248,body,322,16,23,'Sans',MUTED)
    text(c,64,120,'If it helps, expand. If it does not, learn why.',21,'SansBold',INK)
    text(c,64,88,'Jafer Mohammed — Founder and CEO, Aqionlabs.ai   ·   Sumaiyya Sulaiman — Marketing Head',14,'Sans',INK)
    text(c,64,65,'Proposed pilot only. No ICC partnership, athlete permissions or measured uplift are claimed.',13,'Sans',MUTED)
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
      ('THE SOLUTION','Boundary supports the editorial decision before distribution: spot potentially under-covered performances, inspect source facts, check athlete permission, approve a story and track fan interest. It complements ICC’s existing creators, multilingual coverage and fan products.'),
      ('WHAT RUNS TODAY','The public browser prototype uses six fictional athletes. Editors can adjust a coverage shortlist, make English, Arabic or Hindi drafts from exact scorecard facts, inspect source IDs, approve or withdraw stories, try fan actions and export demo evidence. There is no ICC integration or live AI.'),
      ('PROPOSED ICC TEST','With an ICC or member-body editorial partner, define permitted data and athlete permission rules for one women’s tournament. Two editors would use Boundary alongside the current workflow, then compare coverage breadth, fan response, factual accuracy and editor time. No pilot result is claimed.'),
    ]
    y=632
    for title,body in sections:
        label(c,40,y,title,GOLD);y-=26
        y=multiline(c,40,y,body,515,12.5,18,'Sans',INK)-25
    divider(c,40,105,515)
    text(c,40,82,'Jafer Mohammed · Founder and CEO, Aqionlabs.ai',11.6,'SansBold',INK)
    text(c,40,64,'Sumaiyya Sulaiman · Marketing Head',11.6,'SansBold',INK)
    text(c,40,40,'boundary.aqionlabs.com/web/  ·  Demo video: boundary.aqionlabs.com/Boundary-Demo.mp4',9,'Sans',MUTED)

    c.showPage();c.save()

def build_walkthrough():
    """Eight visual chapters for the narrated MP4; not a live screen recording."""
    c=canvas.Canvas(str(ROOT/'Boundary-Walkthrough-Frames.pdf'),pagesize=(W,H),pageCompression=1,invariant=1)
    c.setTitle('Boundary | Demo walkthrough frames')
    rect(c,0,0,W,H,DARK)
    label(c,64,650,'BOUNDARY  /  A WORKING PUBLIC PROTOTYPE',GOLD)
    multiline(c,64,520,'Make the\nperformance seen.',670,73,72,'Serif',BONE)
    multiline(c,66,277,'From an overlooked scorecard to a source-linked story and an intentional fan action.',580,23,32,'Sans',BONE)
    field(c,1010,350,1.2)
    label(c,64,85,'ICC × IGNYTE  ·  PROTOTYPE TRACK  ·  FICTIONAL DATA',GOLD)
    c.showPage()

    chapters=[
        ('01  /  DISCOVER','Find the story','A transparent score highlights an exposure gap. An editor adjusts the balance and chooses who merits review.','01-coverage.jpg'),
        ('02  /  VERIFY','Keep the facts attached','Numeric facts flow from a fictional scorecard into a language template. The source ID is available to inspect.','02-studio.jpg'),
        ('03  /  APPROVE','The editor has the final say','Only an approved story with current permission can enter the fan preview.','03-approved.jpg'),
        ('04  /  CONNECT','Give fans a next step','The reader can register follow, learn or watch interest. No real account or subscription is created.','04-fan.jpg'),
        ('05  /  MEASURE','Count what happened','The impact view shows demo click events. They are not distinct fans or proof of growth.','05-impact.jpg'),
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
        multiline(c,74,139,'Public demo · fictional athletes · editor controlled',285,15,19,'Sans',INK)
        image_box(c,ROOT/'evidence'/photo,418,83,798,504,source_left=.23,source_bottom=.32 if photo in {'02-studio.jpg','03-approved.jpg'} else 0)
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
