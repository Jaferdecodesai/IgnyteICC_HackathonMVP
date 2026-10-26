"""Boundary editorial workflow. Synthetic fixtures; no external publishing."""
import copy
import json
import math
import sqlite3
import time
import uuid
from contextlib import contextmanager
from pathlib import Path

FIXTURES = [
    dict(id='amina', name='Amina Rahman', team='Harbour XI', role='All-rounder', runs=68, balls=42, wickets=2, impressions=2400, consent=True, color='#DDE6D3'),
    dict(id='leela', name='Leela Shah', team='Desert XI', role='Bowler', runs=12, balls=10, wickets=4, impressions=1800, consent=True, color='#F1E4CC'),
    dict(id='maya', name='Maya Fernando', team='Coastal XI', role='Batter', runs=82, balls=53, wickets=0, impressions=31000, consent=True, color='#E4DCEB'),
    dict(id='sara', name='Sara Noor', team='Valley XI', role='All-rounder', runs=45, balls=31, wickets=1, impressions=800, consent=True, color='#D9E8E8'),
    dict(id='noura', name='Noura Khalil', team='Oasis XI', role='Bowler', runs=8, balls=9, wickets=3, impressions=900, consent=False, color='#EEDBD3'),
    dict(id='ella', name='Ella Morgan', team='Forest XI', role='Batter', runs=61, balls=46, wickets=0, impressions=18000, consent=True, color='#E5E5D8'),
]

class WorkflowError(ValueError):
    pass

class Engine:
    def __init__(self, path):
        self.path = str(path)
        with self.db() as db:
            db.executescript('CREATE TABLE IF NOT EXISTS athletes (id TEXT PRIMARY KEY, payload TEXT); CREATE TABLE IF NOT EXISTS stories (id TEXT PRIMARY KEY, payload TEXT); CREATE TABLE IF NOT EXISTS events (id TEXT PRIMARY KEY, payload TEXT);')
            if not db.execute('SELECT COUNT(*) FROM athletes').fetchone()[0]:
                self.seed(db)

    @contextmanager
    def db(self):
        connection = sqlite3.connect(self.path, timeout=10)
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def seed(self, db):
        for row in FIXTURES:
            data = dict(row, source={'id': f'scorecard-{row["id"]}', 'title': 'Fictional exhibition scorecard · 04 Oct 2026'})
            db.execute('INSERT INTO athletes VALUES (?,?)', (row['id'], json.dumps(data)))

    def rows(self, db, table):
        # Table names are internal constants, never request input.
        return [json.loads(r[0]) for r in db.execute(f'SELECT payload FROM {table}')]

    def rank(self, weight=70, athletes=None):
        if not isinstance(weight, (float,int)) or not math.isfinite(weight) or not 0 <= weight <= 100:
            raise WorkflowError('Coverage weight must be between 0 and 100.')
        if athletes is None:
            with self.db() as db:
                athletes = self.rows(db, 'athletes')
        rows = copy.deepcopy(athletes)
        for a in rows:
            # Transparent editorial heuristic, not an estimate of athlete value or bias.
            a['merit'] = round(a['runs'] + 20 * a['wickets'], 2)
        total_merit = sum(a['merit'] for a in rows) or 1
        total_impressions = sum(a['impressions'] for a in rows) or 1
        max_merit = max(a['merit'] for a in rows) or 1
        for a in rows:
            a['share'] = round(a['impressions'] / total_impressions * 100, 2)
            a['merit_share'] = round(a['merit'] / total_merit * 100, 2)
            a['gap'] = round(a['merit_share'] - a['share'], 2)
            undercoverage = max(0, 1 - a['share'] / max(a['merit_share'], .01))
            a['priority'] = round((1-weight/100)*a['merit']/max_merit*100 + weight*undercoverage, 1)
            a['eligible'] = a['consent']
        rows.sort(key=lambda a: (a['consent'], a['priority']), reverse=True)
        imported = any(a['source']['id'].startswith('import-') for a in rows)
        dataset = 'Locally imported demonstration data; uploader-provided and unverified.' if imported else 'Synthetic six-player exhibition; illustrative, not validated fairness measurement.'
        return {'athletes':rows, 'coverage':{'weight':weight, 'impressions':total_impressions, 'eligible':sum(a['consent'] for a in rows), 'formula':'Performance proxy = runs + 20 × wickets. Coverage gap = performance share − impression share. Editorial priority blends normalized performance with relative undercoverage. Consent is a hard gate.', 'dataset':dataset}}

    def state(self):
        with self.db() as db:
            athletes = self.rows(db, 'athletes')
            stories = self.rows(db, 'stories')
            events = self.rows(db, 'events')
        return dict(self.rank(70,athletes), stories=stories, events=events, metrics={'published':sum(s['status']=='approved' for s in stories), 'fan_actions':sum(e['type']=='fan_action' for e in events)}, mode='demo', notice='Demonstration data only. Template-generated copy; no live model or public publishing.')

    def public_story(self, story_id):
        """Return only an approved, currently permitted story and its display facts."""
        if not isinstance(story_id, str) or len(story_id) != 32 or any(c not in '0123456789abcdef' for c in story_id):
            return None
        with self.db() as db:
            row = db.execute('SELECT payload FROM stories WHERE id=?', (story_id,)).fetchone()
            if not row:
                return None
            story = json.loads(row[0])
            if story['status'] != 'approved':
                return None
            athlete_row = db.execute('SELECT payload FROM athletes WHERE id=?', (story['athlete_id'],)).fetchone()
            if not athlete_row:
                return None
            athlete = json.loads(athlete_row[0])
            if not athlete['consent']:
                return None
            return {
                'story': {key: story[key] for key in ('id', 'title', 'body', 'language', 'created_at', 'sources')},
                'athlete': {key: athlete[key] for key in ('id', 'name', 'team', 'role', 'runs', 'balls', 'wickets', 'source')},
                'notice': 'Fictional demonstration article. Not published by ICC.'
            }

    def event(self, db, kind, **kwargs):
        event = dict(id=uuid.uuid4().hex, type=kind, timestamp=time.time(), **kwargs)
        db.execute('INSERT INTO events VALUES (?,?)',(event['id'],json.dumps(event)))

    def generate(self, athlete_id, language):
        if language not in ('en','ar','hi'):
            raise WorkflowError('Choose English, Arabic or Hindi.')
        with self.db() as db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT payload FROM athletes WHERE id=?',(athlete_id,)).fetchone()
            if not row:
                raise WorkflowError('Athlete not found.')
            a = json.loads(row[0])
            if not a['consent']:
                raise WorkflowError('Story creation is blocked: athlete permission is withdrawn.')
            facts = f"{a['runs']} runs from {a['balls']} balls; {a['wickets']} wickets."
            imported = a['source']['id'].startswith('import-')
            context = {
                'en': 'These locally imported demonstration figures have not been independently verified.' if imported else 'This is a fictional exhibition scorecard.',
                'ar': 'هذه بيانات تجريبية مستوردة محلياً ولم يتم التحقق منها بشكل مستقل.' if imported else 'هذه بيانات مباراة تجريبية خيالية.',
                'hi': 'ये स्थानीय रूप से आयात किए गए प्रदर्शन आंकड़े हैं, जिनका स्वतंत्र सत्यापन नहीं हुआ है।' if imported else 'यह एक काल्पनिक प्रदर्शनी मैच का स्कोरकार्ड है।',
            }[language]
            if language == 'en':
                title=f"{a['name']}: a performance worth discovering"
                body=f"{a['name']} contributed {a['runs']} runs from {a['balls']} balls and took {a['wickets']} wickets for {a['team']}. {context} Explore the numbers, learn the game, and follow the next story."
            elif language == 'ar':
                title=f"{a['name']}: أداء يستحق الاهتمام"
                body=f"سجلت {a['name']} عدد {a['runs']} من الركضات من {a['balls']} كرة، وأخذت {a['wickets']} ويكيت لصالح فريق {a['team']}. {context} اكتشفوا تفاصيل الأداء وتعرّفوا على اللعبة وتابعوا القصة التالية."
            else:
                title=f"{a['name']}: एक प्रदर्शन जिसे जानना चाहिए"
                body=f"{a['name']} ने {a['team']} के लिए {a['balls']} गेंदों पर {a['runs']} रन बनाए और {a['wickets']} विकेट लिए। {context} प्रदर्शन को जानें, खेल को समझें और अगली कहानी देखें।"
            story=dict(id=uuid.uuid4().hex,athlete_id=a['id'],athlete_name=a['name'],language=language,title=title,body=body,sources=[a['source']],facts=facts,status='draft',mode='template',created_at=time.time(),trace=[{'step':'Consent','status':'passed','detail':'Permission checked against current athlete record.'},{'step':'Retrieve','status':'passed','detail':a['source']['id']},{'step':'Compose','status':'passed','detail':'Versioned template '+language+'-v1; numeric facts inserted directly.'},{'step':'Review','status':'pending','detail':'Editorial approval required; no external publishing tool.'}])
            db.execute('INSERT INTO stories VALUES (?,?)',(story['id'],json.dumps(story)))
            self.event(db,'draft_created',story_id=story['id'],athlete_id=a['id'],language=language)
            return story

    def approve(self, story_id):
        with self.db() as db:
            db.execute('BEGIN IMMEDIATE')
            row=db.execute('SELECT payload FROM stories WHERE id=?',(story_id,)).fetchone()
            if not row: raise WorkflowError('Story not found.')
            s=json.loads(row[0])
            a=json.loads(db.execute('SELECT payload FROM athletes WHERE id=?',(s['athlete_id'],)).fetchone()[0])
            if not a['consent'] or s['status']=='withdrawn':
                raise WorkflowError('Approval blocked: permission was withdrawn. Create a fresh draft after permission is restored.')
            if s['status']=='approved': return s
            s['status']='approved'
            s['trace'][-1]={'step':'Review','status':'passed','detail':'Approved by demo editor. Available in browser fan preview only.'}
            db.execute('UPDATE stories SET payload=? WHERE id=?',(json.dumps(s),s['id']))
            self.event(db,'approved',story_id=s['id'])
            return s

    def consent(self, athlete_id, consent):
        if type(consent) is not bool: raise WorkflowError('Permission must be true or false.')
        with self.db() as db:
            db.execute('BEGIN IMMEDIATE')
            row=db.execute('SELECT payload FROM athletes WHERE id=?',(athlete_id,)).fetchone()
            if not row: raise WorkflowError('Athlete not found.')
            a=json.loads(row[0]); a['consent']=consent
            db.execute('UPDATE athletes SET payload=? WHERE id=?',(json.dumps(a),athlete_id))
            if not consent:
                for s in self.rows(db,'stories'):
                    if s['athlete_id']==athlete_id:
                        s['status']='withdrawn'
                        db.execute('UPDATE stories SET payload=? WHERE id=?',(json.dumps(s),s['id']))
            self.event(db,'consent_changed',athlete_id=athlete_id,consent=consent)
        return self.state()

    def fan_action(self, story_id, action):
        if action not in ('follow','learn','watch'): raise WorkflowError('Unsupported fan action.')
        with self.db() as db:
            db.execute('BEGIN IMMEDIATE')
            row=db.execute('SELECT payload FROM stories WHERE id=?',(story_id,)).fetchone()
            if not row or json.loads(row[0])['status']!='approved': raise WorkflowError('Only approved stories accept fan actions.')
            self.event(db,'fan_action',story_id=story_id,action=action)
        return {'metrics':self.state()['metrics'],'notice':'Recorded locally; no real subscription or ticket transaction.'}

    def reset(self):
        with self.db() as db:
            for table in ('stories','events','athletes'): db.execute(f'DELETE FROM {table}')
            self.seed(db)
        return self.state()

    def import_dataset(self, athletes):
        if not isinstance(athletes,list) or not 2 <= len(athletes) <= 100:
            raise WorkflowError('Import 2–100 athlete records as a JSON array.')
        clean=[]; ids=set()
        for a in athletes:
            if not isinstance(a,dict):raise WorkflowError('Each athlete must be an object.')
            row={}
            for key in ('id','name','team','role'):
                value=a.get(key)
                if not isinstance(value,str) or not 1 <= len(value.strip()) <= 80: raise WorkflowError('Invalid '+key)
                row[key]=value.strip()
            if not row['id'].replace('-','').replace('_','').isalnum() or row['id'] in ids:raise WorkflowError('Athlete IDs must be unique letters/numbers/underscores/hyphens.')
            ids.add(row['id'])
            for key in ('runs','balls','wickets','impressions'):
                value=a.get(key)
                if type(value) is not int or not 0 <= value <= (100000000 if key=='impressions' else 1000):raise WorkflowError('Invalid nonnegative integer: '+key)
                row[key]=value
            if row['wickets']>10:raise WorkflowError('Wickets must be 0–10.')
            if type(a.get('consent')) is not bool:raise WorkflowError('Consent must be explicit true or false.')
            row.update(consent=a['consent'],color='#DDE6D3',source={'id':'import-'+row['id'],'title':'Locally imported scorecard · uploader-provided, unverified'})
            clean.append(row)
        with self.db() as db:
            db.execute('BEGIN IMMEDIATE')
            # Import replaces current demo cohort. Existing stories must never be rebound to new identities.
            for table in ('stories','events','athletes'):db.execute(f'DELETE FROM {table}')
            for row in clean:db.execute('INSERT INTO athletes VALUES (?,?)',(row['id'],json.dumps(row)))
            self.event(db,'dataset_imported',count=len(clean))
        return self.state()
