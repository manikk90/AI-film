import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
import agent_runtime as a


def response(rid, text='draft', agent=None):
    msg={'type':'message','role':'assistant','content':[{'type':'output_text','text':text}]}
    if agent:
        msg.update(agent={'agent_name':agent},phase='final_answer')
    return {'id':rid,'status':'completed','model':'test','output':[msg],'usage':{'total_tokens':12}}


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.file=self.root/'manifest.json'
        self.data={'objective':'Test','source':'Fictional brief','locks':['No changes'], 'workers':[{'id':'writer','goal':'Write'},{'id':'director','goal':'Direct'}]}
        self.write()

    def write(self):
        self.file.write_text(json.dumps(self.data), encoding='utf-8')

    def plan(self):
        return a.load_plan(self.file, [self.root])

    def test_plan(self):
        self.assertEqual(len(self.plan()['workers']),2)

    def test_reject_duplicate_worker(self):
        self.data['workers'][1]['id']='writer';self.write()
        with self.assertRaises(a.Blocked):self.plan()

    def test_missing_skill(self):
        self.data['workers'][0]['skill']='ai-writer';self.write()
        with self.assertRaises(a.Blocked):self.plan()

    def test_local_skill(self):
        folder=self.root/'ai-writer';folder.mkdir();(folder/'SKILL.md').write_text('writer rules')
        self.data['workers'][0]['skill']='ai-writer';self.write()
        self.assertEqual(self.plan()['workers'][0]['hashes']['SKILL.md'],a.digest('writer rules'))

    def test_path_escape(self):
        folder=self.root/'ai-writer';folder.mkdir();(folder/'SKILL.md').write_text('rules')
        (self.root/'outside.md').write_text('private')
        self.data['workers'][0].update(skill='ai-writer', resources=['../outside.md']);self.write()
        with self.assertRaises(a.Blocked):self.plan()

    def test_duplicate_skill(self):
        for root in (self.root/'one', self.root/'two'):
            folder=root/'ai-writer';folder.mkdir(parents=True);(folder/'SKILL.md').write_text('rules')
        self.data['workers'][0]['skill']='ai-writer';self.write()
        with self.assertRaises(a.Blocked):a.load_plan(self.file,[self.root/'one',self.root/'two'])

    def test_hosted_payload(self):
        b=a.hosted_request(self.plan(),'test',2500,3)
        self.assertEqual(b['multi_agent'],{'enabled':True,'max_concurrent_subagents':3})
        self.assertFalse(b['store']);self.assertNotIn('tools',b);self.assertNotIn('max_tool_calls',b)

    def test_hosted_receipt(self):
        r=response('r1','root','/root')
        r['output'] += [{'type':'multi_agent_call','action':'spawn_agent'}, {'type':'multi_agent_call_output','action':'spawn_agent','output':[{'type':'output_text','text':'{"task_name":"/root/writer"}'}]}]
        for name in ('writer','director','qc'):
            r['output'] += response('x','result','/root/'+name)['output']
        out=a.run(self.plan(),'hosted','test',500,3,lambda body,hosted:r)
        self.assertEqual(out['spawned_agents'],['/root/writer'])
        self.assertEqual(len(out['observed_final_workers']),3)
        self.assertEqual(out['output'],'root')
        self.assertEqual(out['delegation_status'],'worker_count_observed_roles_unverified')

    def test_no_false_hosted_completion(self):
        out=a.run(self.plan(),'hosted','test',500,3,lambda b,h:response('r','says workers ran','/root'))
        self.assertEqual(out['delegation_status'],'incomplete_or_unexposed_worker_evidence')

    def test_incomplete_response(self):
        r=response('r');r['status']='incomplete'
        with self.assertRaises(a.Blocked):a.receipt(r)

    def test_distinct_parallel_and_qc(self):
        requests=[];lock=threading.Lock();barrier=threading.Barrier(2,timeout=3)
        def fake(body,hosted):
            with lock:
                requests.append(body);i=len(requests)
            if 'ASSIGNMENT:' in body['input']:barrier.wait()
            return response('r'+str(i),'result'+str(i))
        out=a.run(self.plan(),'workers','test',500,2,fake)
        self.assertEqual(out['delegation_status'],'distinct_responses_observed')
        self.assertEqual(len(requests),4)
        self.assertTrue(all('previous_response_id' not in b and 'multi_agent' not in b for b in requests))
        self.assertIn('DRAFTS:',requests[2]['input']);self.assertNotIn('QC:',requests[2]['input'])
        self.assertIn('QC:',requests[3]['input'])

    def test_worker_failure_preserves_partial(self):
        def fake(b,h):
            if '"id": "writer"' in b['input']:raise a.Blocked('limit')
            return response('director')
        out=a.run(self.plan(),'workers','test',500,2,fake)
        self.assertEqual(out['delegation_status'],'blocked_worker_failure');self.assertEqual(len(out['workers']),1)

    def test_duplicate_ids_block(self):
        r=a.run(self.plan(),'workers','test',500,2,lambda b,h:response('same'))
        self.assertEqual(r['delegation_status'],'blocked_duplicate_response_ids')

    def test_dry_run_no_network(self):
        with patch('agent_runtime.urllib.request.build_opener',side_effect=AssertionError('network')):
            path=self.root/'receipt.json'
            self.assertEqual(a.main([str(self.file),'--output',str(path)]),0)
            self.assertEqual(json.loads(path.read_text())['status'],'dry_run_no_requests')
            self.assertEqual(a.main([str(self.file),'--output',str(path)]),2)

    def test_live_without_key(self):
        with patch.dict('os.environ',{},clear=True):
            with patch('agent_runtime.urllib.request.build_opener',side_effect=AssertionError('network')):
                self.assertEqual(a.main([str(self.file),'--live','--model','test','--output',str(self.root/'live.json')]),2)

if __name__=='__main__':unittest.main()
