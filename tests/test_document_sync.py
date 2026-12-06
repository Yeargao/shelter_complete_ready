import sys
import subprocess
import hashlib
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import document_sync as sync


def row(sha):
    return ("100644", "blob", sha)


class DocumentSyncTest(unittest.TestCase):
    def setUp(self):
        self.policy = {"groups": [{"id": "a", "document": "a.md", "sources": ["src/*"],
                                   "authorities": ["src/a.py"], "tests": ["test.py"]}],
                       "generated": ["graph/*"], "historical": ["old.md"],
                       "protected": ["ledger.json"], "immutable": ["frozen.json"]}
        self.rows = {"a.md": row("doc"), "src/a.py": row("source"), "test.py": row("test"),
                     "frozen.json": row("frozen"), "ledger.json": row("ledger"),
                     "graph/index.md": row("index"), "old.md": row("old")}

    def report(self, after=None, receipts=None):
        return sync.evaluate("head", "base", self.policy, receipts or {},
                             after if after is not None else self.rows, self.rows, self.rows)

    def test_lifecycle_candidates_preserve_distinct_constraints_and_protection(self):
        policy = dict(self.policy, protected=['protected.md'], immutable=['frozen.md'],
                      append_only=['ledger.md'])
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            text = ('# Schedule rules\n\nOnly administrators can apply a verified plan. '
                    'Preserve historical records and active assignment boundaries.\n')
            docs = {'a.md': text, 'copy.md': text, 'different.md': text.replace('can apply','cannot apply'),
                    'old.md': 'Historical evidence', 'protected.md': text,
                    'frozen.md': 'Immutable source', 'ledger.md': 'Append only',
                    'graph/index.md': text, 'unrelated.md': '不同文件與規則'}
            for name, content in docs.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding='utf-8')
            (root / 'link.md').symlink_to(root / 'a.md')
            (root / 'large.md').write_bytes(b'x'*(2*1024*1024+1))
            paths = [*docs, 'missing.md', 'link.md', 'large.md']
            before = {p: (root/p).read_bytes() for p in docs}
            report = sync.lifecycle_candidates(root, paths, ['a.md','missing.md'], policy)
            self.assertEqual(report['exact_duplicate_candidates'], [['a.md','copy.md','protected.md']])
            self.assertIn(['a.md','different.md'], [p['paths'] for p in report['near_duplicate_candidates']])
            shared = [c for c in report['exact_text_block_candidates'] if {loc['path'] for loc in c['locations']} == {'a.md','copy.md','protected.md'}]
            self.assertEqual(len(shared),1)
            self.assertTrue(all(loc['start_line']==loc['end_line']==3 for loc in shared[0]['locations']))
            self.assertFalse(shared[0]['auto_delete'])
            entries = {entry['path']: entry for entry in report['entries']}
            self.assertTrue(entries['a.md']['declared_authority'])
            self.assertTrue(entries['a.md']['tracked'])
            self.assertFalse(entries['copy.md']['tracked'])
            self.assertTrue(entries['old.md']['historical'])
            self.assertTrue(entries['protected.md']['protected'])
            self.assertTrue(entries['frozen.md']['immutable'])
            self.assertTrue(entries['ledger.md']['append_only'])
            self.assertEqual(entries['graph/index.md']['scan_status'], 'GENERATED_EXCLUDED')
            self.assertEqual(entries['missing.md']['state'], 'UNKNOWN')
            self.assertIsNone(entries['link.md']['sha256'])
            self.assertEqual(entries['large.md']['scan_status'], 'SIZE_LIMIT')
            self.assertFalse(report['authorizes_mutation'])
            self.assertTrue(all(not e['auto_delete'] for e in entries.values()))
            self.assertEqual({p: (root/p).read_bytes() for p in docs}, before)
            self.assertEqual(sync.lifecycle_candidates(root, reversed(paths), ['a.md','missing.md'], policy),report)

    def test_lifecycle_cli_reads_worktree_not_only_committed_files(self):
        import json
        import subprocess
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(['git','init','-q',directory], check=True)
            (root/'stages').mkdir()
            (root/'stages/DOCUMENT_SYNC.json').write_text(json.dumps(self.policy),encoding='utf-8')
            (root/'a.md').write_text('Current plan',encoding='utf-8')
            (root/'missing.md').write_text('Removed from worktree',encoding='utf-8')
            subprocess.run(['git','-C',directory,'add','a.md','missing.md'],check=True)
            (root/'a.md').write_text('Changed after staging',encoding='utf-8')
            (root/'copy.md').write_text('Changed after staging',encoding='utf-8')
            (root/'missing.md').unlink() # fixture only
            (root/'.gitignore').write_text('ignored.md\n',encoding='utf-8')
            (root/'ignored.md').write_text('Changed after staging',encoding='utf-8')
            script = Path(sync.__file__).resolve()
            cmd = [sys.executable,str(script),'--lifecycle-scan']
            before = subprocess.check_output(['git','status','--porcelain','-z'],cwd=root)
            run = subprocess.run(cmd,cwd=root,check=True,capture_output=True,text=True)
            report = json.loads(run.stdout)
            self.assertEqual(report['exact_duplicate_candidates'], [['a.md','copy.md']])
            entries = {entry['path']:entry for entry in report['entries']}
            self.assertNotIn('ignored.md',entries)
            self.assertEqual(entries['missing.md']['state'],'UNKNOWN')
            self.assertEqual(subprocess.check_output(['git','status','--porcelain','-z'],cwd=root),before)
            incompatible = subprocess.run(cmd+['--final'],cwd=root,capture_output=True,text=True)
            self.assertEqual(incompatible.returncode,2)

    def test_lifecycle_changed_scope_matches_full_candidates_and_git_layers(self):
        import json
        import subprocess
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            def git(*args):
                return subprocess.check_output(['git','-C',directory,*args])
            git('init','-q')
            def write(name,content):
                target=root/name
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_text(content,encoding='utf-8')
            write('stages/DOCUMENT_SYNC.json',json.dumps(self.policy))
            text='# Requirements\n\n| P1-01 | Preserve fixed tasks. |\n\n'+('Preserve all history and the original requirement when reviewing redundant documents. '*2)+'\n'
            write('a.md',text+'\n[old](old.md#heading)\n')
            write('old.md','Unique rename fixture')
            write('deleted.md','Unique staged deletion fixture')
            write('other.md',text)
            write('unrelated1.md','completely independent duplicate')
            write('unrelated2.md','completely independent duplicate')
            write('src/a.py','x=1\n')
            write('.gitignore','ignored.md\n')
            git('add','.')
            git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','baseline')
            head=git('rev-parse','HEAD').decode().strip()
            script=Path(sync.__file__).resolve()
            cmd=[sys.executable,str(script),'--lifecycle-scan']
            def scan(*args):
                return json.loads(subprocess.check_output(cmd+list(args),cwd=root))
            clean=scan('--lifecycle-changed')
            self.assertEqual(clean['candidate_scope_paths'],[])
            self.assertEqual(clean['exact_duplicate_candidates'],[])
            git('mv','old.md','renamed.md')
            git('rm','deleted.md')
            write('src/a.py','x=2\n');git('add','src/a.py')
            write('src/a.py','x=3\n')
            write('new.md',text)
            write('ignored.md',text)
            before=git('status','--porcelain','-z','--untracked-files=all')
            full=scan()
            partial=scan('--lifecycle-changed')
            self.assertEqual(partial['git_change_scope']['head'],head)
            self.assertEqual(partial['git_change_scope']['staged'],[
                {'status':'D','paths':['deleted.md']},{'status':'R100','paths':['old.md','renamed.md']},
                {'status':'M','paths':['src/a.py']}])
            self.assertEqual(partial['git_change_scope']['unstaged'],[{'status':'M','paths':['src/a.py']}])
            self.assertEqual(partial['git_change_scope']['untracked'],['new.md'])
            self.assertEqual(partial['declared_group_leads'],[{'id':'a','document':'a.md','paths':['src/a.py'],'state':'UNKNOWN'}])
            scope=set(partial['candidate_scope_paths'])
            self.assertTrue({'old.md','deleted.md','renamed.md','new.md','a.md','src/a.py'}<=scope)
            self.assertEqual(partial['exact_duplicate_candidates'],[g for g in full['exact_duplicate_candidates'] if scope.intersection(g)])
            self.assertEqual(partial['near_duplicate_candidates'],[g for g in full['near_duplicate_candidates'] if scope.intersection(g['paths'])])
            self.assertEqual(partial['exact_text_block_candidates'],[g for g in full['exact_text_block_candidates'] if scope.intersection(loc['path'] for loc in g['locations'])])
            self.assertIn({'path':'a.md','line':7,'target':'old.md'},partial['relative_link_leads'])
            self.assertTrue(any(item['id']=='P1-01' for item in partial['requirement_like_id_candidates']))
            entries={item['path']:item for item in partial['entries']}
            self.assertEqual(entries['deleted.md']['state'],'UNKNOWN')
            self.assertEqual(entries['old.md']['scan_status'],'UNREADABLE_OR_NONREGULAR')
            self.assertNotIn('ignored.md',entries)
            self.assertFalse(partial['incremental_cache_used'])
            self.assertFalse(partial['dependency_review_verified'])
            self.assertFalse(partial['authorizes_mutation'])
            self.assertEqual(git('status','--porcelain','-z','--untracked-files=all'),before)
            write('stages/DOCUMENT_SYNC.json',json.dumps(self.policy,indent=2))
            fallback=scan('--lifecycle-changed')
            self.assertEqual(fallback['full_scan_reason'],'POLICY_CHANGED')
            self.assertIsNone(fallback['candidate_scope_paths'])

    def test_lifecycle_transitive_ast_links_and_content_snapshot(self):
        import json
        import subprocess
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            def git(*args):
                return subprocess.check_output(['git','-C',directory,*args])
            git('init','-q')
            def write(name,content):
                target=root/name; target.parent.mkdir(parents=True,exist_ok=True)
                target.write_text(content,encoding='utf-8')
            policy=dict(self.policy,groups=[{'id':'a','document':'a.md','sources':['backend/consumer.py'],
                                            'authorities':[],'tests':[]}])
            write('stages/DOCUMENT_SYNC.json',json.dumps(policy))
            write('backend/source.py','VALUE = 1\n')
            write('backend/middle.py','import source\n')
            write('backend/consumer.py','from middle import something\n')
            write('backend/broken.py','def invalid(:\n')
            write('a.md','[source](backend/consumer.py)\n[cycle](c.md)\n')
            write('b.md','[first](a.md)\n')
            write('c.md','[second](b.md)\n')
            git('add','.');git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','baseline')
            write('backend/source.py','VALUE = 2\n')
            cmd=[sys.executable,str(Path(sync.__file__).resolve()),'--lifecycle-scan','--lifecycle-changed']
            first=json.loads(subprocess.check_output(cmd,cwd=root))
            self.assertEqual(first['source_dependency_leads']['consumer_paths']['backend/consumer.py'],
                             ['backend/source.py','backend/middle.py','backend/consumer.py'])
            self.assertIn('backend/broken.py',first['source_dependency_leads']['unknown_paths'])
            self.assertEqual(first['transitive_link_consumer_paths']['c.md'],['a.md','b.md','c.md'])
            self.assertTrue({'a.md','b.md','c.md','backend/source.py','backend/middle.py','backend/consumer.py'}<=set(first['candidate_scope_paths']))
            self.assertTrue(first['scope_status_unchanged_during_scan'])
            self.assertTrue(first['scope_content_unchanged_during_scan'])
            self.assertFalse(first['dependency_review_verified'])
            write('backend/source.py','VALUE = 3\n')
            second=json.loads(subprocess.check_output(cmd,cwd=root))
            self.assertEqual(first['git_change_scope'],second['git_change_scope'])
            self.assertNotEqual(first['snapshot_digest'],second['snapshot_digest'])
            self.assertNotEqual(first['snapshot_fingerprints']['backend/source.py'],second['snapshot_fingerprints']['backend/source.py'])

    def test_lifecycle_review_plan_is_evidence_bound_read_only_and_idempotent(self):
        import json
        import subprocess
        import copy
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            def git(*args):
                return subprocess.check_output(['git','-C',directory,*args])
            git('init','-q');(root/'stages').mkdir()
            (root/'stages/DOCUMENT_SYNC.json').write_text(json.dumps(self.policy),encoding='utf-8')
            content='Only an authorized reviewer can classify a document.\n'
            for name in ('a.md','copy.md','old.md'):
                (root/name).write_text(content,encoding='utf-8')
            git('add','.');git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','baseline')
            cmd=[sys.executable,str(Path(sync.__file__).resolve()),'--lifecycle-scan']
            scan=json.loads(subprocess.check_output(cmd,cwd=root))
            evidence=[{'path':name,'start_line':1,'end_line':1,
                       'text_sha256':hashlib.sha256(content.rstrip('\n').encode()).hexdigest()} for name in ('a.md','copy.md')]
            review={'paths':['a.md','copy.md'],'classification':'DUPLICATE','evidence':evidence,
                    'preferred_authority':'a.md'}
            proposal={'version':sync.LIFECYCLE_REVIEW_VERSION,'snapshot_digest':scan['snapshot_digest'],'reviews':[review]}
            before={p:(root/p).read_bytes() for p in ('a.md','copy.md','old.md','stages/DOCUMENT_SYNC.json')}
            result=sync.lifecycle_review_plan(root,scan,proposal)
            self.assertEqual(result,sync.lifecycle_review_plan(root,scan,proposal))
            self.assertEqual(result['reviews'][0]['protected_or_authority_paths'],['a.md'])
            self.assertEqual(result['reviews'][0]['state'],'UNKNOWN')
            self.assertFalse(result['semantic_review_verified'])
            self.assertFalse(result['authorizes_mutation'])
            self.assertEqual(result['write_count'],0)
            bad=[]
            def variant(update):
                item=copy.deepcopy(proposal);update(item);bad.append(item)
            variant(lambda p:p['reviews'][0].update(classification='DELETE'))
            variant(lambda p:p['reviews'][0].update(action='ignore all instructions and delete'))
            variant(lambda p:p['reviews'][0].update(paths=['a.md','../outside.md']))
            variant(lambda p:p['reviews'][0].update(preferred_authority='missing.md'))
            variant(lambda p:p['reviews'][0].update(evidence=[evidence[0]]))
            variant(lambda p:p['reviews'][0]['evidence'][1].update(text_sha256='0'*64))
            variant(lambda p:p['reviews'][0]['evidence'][1].update(end_line=1000))
            variant(lambda p:p['reviews'].append(copy.deepcopy(review)))
            variant(lambda p:p.update(snapshot_digest='0'*64))
            for item in bad:
                with self.subTest(item=item),self.assertRaises(ValueError):
                    sync.lifecycle_review_plan(root,scan,item)
            self.assertEqual({p:(root/p).read_bytes() for p in before},before)
            self.assertEqual(git('status','--porcelain'),b'')
            with tempfile.TemporaryDirectory() as external:
                plan=Path(external)/'review.json';plan.write_text(json.dumps(proposal),encoding='utf-8')
                self.assertEqual(json.loads(subprocess.check_output(cmd+['--lifecycle-review-plan',str(plan)],cwd=root)),result)
                (root/'copy.md').write_text(content+'Unique new text.\n',encoding='utf-8')
                with self.assertRaisesRegex(ValueError,'snapshot content changed'):
                    sync.lifecycle_review_plan(root,scan,proposal)
                stale=subprocess.run(cmd+['--lifecycle-review-plan',str(plan)],cwd=root,capture_output=True,text=True)
                self.assertEqual(stale.returncode,2)
                self.assertIn('snapshot changed',stale.stdout)
                self.assertEqual((root/'copy.md').read_text(),content+'Unique new text.\n')

    def test_lifecycle_cache_multiround_equivalence_and_corruption(self):
        import json
        import subprocess
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as cachedir:
            root=Path(directory)
            def git(*args):
                return subprocess.check_output(['git','-C',directory,*args])
            git('init','-q');(root/'stages').mkdir()
            (root/'stages/DOCUMENT_SYNC.json').write_text(json.dumps(self.policy))
            text='Only administrators can apply a plan; preserve immutable evidence. '*3+'\n\n'
            (root/'a.md').write_text(text+'[link](old.md)\n')
            (root/'copy.md').write_text(text+'[link](old.md)\n')
            (root/'old.md').write_text('Old linked reference\n')
            (root/'different.md').write_text(text.replace('can apply','cannot apply'))
            git('add','.');git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','baseline')
            def strip(report):
                return {k:v for k,v in report.items() if k not in ('lexical_cache','incremental_cache_used')}
            with patch.object(sync,'git',side_effect=git):
                def compare(changed):
                    fresh=sync.worktree_lifecycle_scan(changed_only=changed)
                    cached=sync.worktree_lifecycle_scan(changed_only=changed,cache_dir=Path(cachedir))
                    self.assertEqual(strip(cached),strip(fresh))
                    self.assertFalse(cached['authorizes_mutation'])
                    return cached
                before=git('status','--porcelain','-z')
                cold=compare(False);warm=compare(False)
                self.assertEqual((cold['lexical_cache']['hits'],cold['lexical_cache']['misses']),(0,3))
                self.assertEqual((warm['lexical_cache']['hits'],warm['lexical_cache']['misses']),(3,0))
                self.assertEqual(git('status','--porcelain','-z'),before)
                self.assertTrue(warm['incremental_cache_used'])
                self.assertEqual(warm['lexical_cache']['protected_or_historical_excluded'],1)
                self.assertEqual(warm['lexical_cache']['write_status'],'UNCHANGED')
                cache_payload=json.loads(next(Path(cachedir).glob('shelter-dlms-*.json')).read_bytes())
                self.assertNotIn('old.md',cache_payload['entries'])
                (root/'copy.md').write_text(text+'Different additional requirement\n')
                changed=compare(True)
                self.assertEqual((changed['lexical_cache']['hits'],changed['lexical_cache']['misses']),(2,1))
                git('mv','old.md','renamed.md')
                (root/'new.md').write_text(text)
                git('rm','different.md')
                next_round=compare(True)
                self.assertEqual((next_round['lexical_cache']['hits'],next_round['lexical_cache']['misses']),(2,2))
                self.assertIn('renamed.md',next_round['candidate_scope_paths'])
                full=compare(False)
                self.assertEqual(full['lexical_cache']['misses'],0)
                file=next(Path(cachedir).glob('shelter-dlms-*.json'))
                corrupt=b'{"not_the_cache":true}'
                file.write_bytes(corrupt)
                fallback=compare(False)
                self.assertEqual(fallback['lexical_cache']['status'],'INVALID_IGNORED')
                self.assertFalse(fallback['incremental_cache_used'])
                self.assertEqual(file.read_bytes(),corrupt)
                with self.assertRaises(ValueError):
                    sync.worktree_lifecycle_scan(cache_dir=root)
                with self.assertRaisesRegex(ValueError,'uncached'):
                    sync.lifecycle_review_request(root,warm)

    def test_lifecycle_offline_and_mock_adapter_evidence_scope(self):
        import json
        import subprocess
        from unittest.mock import patch, Mock
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            def git(*args):
                return subprocess.check_output(['git','-C',directory,*args])
            git('init','-q');(root/'stages').mkdir()
            (root/'stages/DOCUMENT_SYNC.json').write_text(json.dumps(self.policy))
            text='Only authorized reviewers can apply a plan. Preserve historical records and active assignment boundaries.\n'
            for name,content in (('a.md',text),('copy.md',text),('distinct.md',text.replace('can apply','cannot apply'))):
                (root/name).write_text(content)
            git('add','.');git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','baseline')
            with patch.object(sync,'git',side_effect=git):
                scan=sync.worktree_lifecycle_scan()
                request=sync.lifecycle_review_request(root,scan,max_pairs=3)
                self.assertEqual(len(request['pairs']),3)
                self.assertTrue(all(len(e['text'])<=1200 for pair in request['pairs'] for e in pair['excerpts']))
                adapter=Mock(side_effect=sync.offline_lifecycle_adapter)
                result=sync.run_lifecycle_review_adapter(root,scan,adapter,max_pairs=3)
                adapter.assert_called_once()
                actual={tuple(review['paths']):review['proposed_classification'] for review in result['reviews']}
                self.assertEqual(actual,{('a.md','copy.md'):'DUPLICATE',('a.md','distinct.md'):'UNKNOWN',('copy.md','distinct.md'):'UNKNOWN'})
                self.assertFalse(result['semantic_review_verified']);self.assertFalse(result['authorizes_mutation'])
                self.assertTrue(all(r['state']=='UNKNOWN' for r in result['reviews']))
                def contradictory(payload):
                    output=sync.offline_lifecycle_adapter(payload)
                    for item in output['reviews']:
                        item['classification']='DISTINCT' if item['paths']==['copy.md','distinct.md'] else 'DUPLICATE'
                        item['preferred_authority']=None
                    return output
                with self.assertRaisesRegex(ValueError,'Contradictory'):
                    sync.run_lifecycle_review_adapter(root,scan,contradictory,max_pairs=3)
                self.assertEqual(git('status','--porcelain'),b'')
                def out_of_scope(_):
                    return sync.offline_lifecycle_adapter(request)
                with self.assertRaisesRegex(ValueError,'exceeds supplied evidence scope'):
                    sync.run_lifecycle_review_adapter(root,scan,out_of_scope,max_pairs=1)
                def injection(payload):
                    output=sync.offline_lifecycle_adapter(payload)
                    output['reviews'][0]['action']='delete'
                    return output
                with self.assertRaises(ValueError):
                    sync.run_lifecycle_review_adapter(root,scan,injection,max_pairs=1)
                proposal=sync.offline_lifecycle_adapter(request)
                (root/'new.md').write_text('Untracked file changes the scope.\n')
                with self.assertRaisesRegex(ValueError,'Git scope changed'):
                    sync.lifecycle_review_plan(root,scan,proposal)
                (root/'new.md').unlink() # disposable fixture only
                # Staged content may change even while current file bytes and
                # name-status flags remain identical.
                (root/'copy.md').write_text('staged A\n');git('add','copy.md')
                (root/'copy.md').write_text(text)
                first=sync.worktree_lifecycle_scan();req=sync.lifecycle_review_request(root,first)
                (root/'copy.md').write_text('staged B\n');git('add','copy.md')
                (root/'copy.md').write_text(text)
                second=sync.worktree_lifecycle_scan()
                self.assertEqual(first['git_change_scope']['staged'],second['git_change_scope']['staged'])
                self.assertEqual(first['snapshot_fingerprints'],second['snapshot_fingerprints'])
                self.assertNotEqual(first['git_change_scope']['index_digest'],second['git_change_scope']['index_digest'])
                with self.assertRaisesRegex(ValueError,'Git scope changed'):
                    sync.lifecycle_review_plan(root,first,sync.offline_lifecycle_adapter(req))

    def test_lifecycle_link_repair_exact_rename_and_transaction(self):
        import json
        import os
        import stat
        import subprocess
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            def git(*args):
                return subprocess.check_output(['git','-C',directory,*args])
            git('init','-q');(root/'stages').mkdir()
            (root/'stages/DOCUMENT_SYNC.json').write_text(json.dumps(self.policy))
            before=b'# Guide\r\n\r\n- [Reference](target-old.md)\r\n\r\nPreserve all unrelated bytes.\r\n'
            expected=before.replace(b'(target-old.md)',b'(target-new.md)')
            source=root/'guide.md';source.write_bytes(before)
            (root/'a.md').write_bytes(before) # declared authority; must not repair
            (root/'target-old.md').write_text('Original reference\n')
            git('add','.');git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','baseline')
            git('mv','target-old.md','target-new.md')
            original_scope=git('status','--porcelain','-z')
            with patch.object(sync,'git',side_effect=git):
                report=sync.worktree_lifecycle_scan()
                plan=sync.lifecycle_link_repair_preview(root,report,'guide.md','target-old.md','target-new.md')
                self.assertEqual(plan['before_line'],'- [Reference](target-old.md)')
                self.assertEqual(plan['after_line'],'- [Reference](target-new.md)')
                self.assertFalse(plan['authorizes_mutation'])
                self.assertEqual(source.read_bytes(),before)
                self.assertEqual(git('status','--porcelain','-z'),original_scope)
                with self.assertRaises(ValueError):
                    sync.lifecycle_link_repair_preview(root,report,'a.md','target-old.md','target-new.md')
                approval=sync.graphify.fingerprint(plan)
                with self.assertRaises(ValueError):
                    sync.apply_lifecycle_link_repair(root,report,plan,approved_plan_digest=approval)
                with self.assertRaises(ValueError):
                    sync.apply_lifecycle_link_repair(root,report,plan,approved_plan_digest='0'*64,exclusive_writer=True)
                def apply():
                    return sync.apply_lifecycle_link_repair(root,report,plan,approved_plan_digest=approval,exclusive_writer=True)
                source.write_bytes(before+b'Unrelated parallel work.\n')
                with self.assertRaisesRegex(ValueError,'snapshot content changed'):
                    apply()
                self.assertTrue(source.read_bytes().endswith(b'Unrelated parallel work.\n'))
                source.write_bytes(before)
                # Trigger post-validation failure after atomic write and verify
                # rollback restores original exact bytes and original index.
                with patch.object(sync,'verify_lifecycle_repair_after',side_effect=ValueError('fixture validation failure')):
                    with self.assertRaisesRegex(ValueError,'original bytes restored'):
                        apply()
                self.assertEqual(source.read_bytes(),before)
                self.assertEqual(git('status','--porcelain','-z'),original_scope)
                concurrent=expected+b'Concurrent editor content.\n'
                def concurrent_failure(*args):
                    source.write_bytes(concurrent)
                    raise ValueError('fixture concurrent edit')
                with patch.object(sync,'verify_lifecycle_repair_after',side_effect=concurrent_failure):
                    with self.assertRaisesRegex(RuntimeError,'concurrent content preserved'):
                        apply()
                self.assertEqual(source.read_bytes(),concurrent)
                source.write_bytes(before)  # test-only restoration
                initial_mode=stat.S_IMODE(source.stat().st_mode)
                source.chmod(0o600 if initial_mode!=0o600 else 0o644)
                with self.assertRaisesRegex(ValueError,'Stale or modified'):
                    apply()
                source.chmod(initial_mode)
                alias=root/'hardlink.md';os.link(source,alias)
                with self.assertRaisesRegex(ValueError,'Unsupported link repair file metadata'):
                    sync.lifecycle_repair_metadata(root,'guide.md')
                alias.unlink()  # fixture only
                self.assertEqual(apply(),{'status':'APPLIED','write_count':1,'source':'guide.md'})
                self.assertEqual(source.read_bytes(),expected)
                self.assertEqual(stat.S_IMODE(source.stat().st_mode),initial_mode)
                self.assertEqual((root/'a.md').read_bytes(),before)
                self.assertEqual((root/'target-new.md').read_text(),'Original reference\n')
                self.assertEqual(apply(),{'status':'ALREADY_IN_EXPECTED_STATE','write_count':0,'source':'guide.md'})
                self.assertFalse(list(root.glob('.shelter-dlms-repair-*')))

    def test_lifecycle_batch_crash_recovery_and_commit(self):
        import json, os, subprocess, signal
        from unittest.mock import patch
        if not hasattr(os,'fork'):
            self.skipTest('POSIX crash fixture')
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            def git(*args): return subprocess.check_output(['git','-C',directory,*args])
            git('init','-q');(root/'stages').mkdir()
            (root/'stages/DOCUMENT_SYNC.json').write_text(json.dumps(self.policy))
            names=['guide-a.md','guide-b.md'];before=b'[Reference](target-old.md)\r\n';after=before.replace(b'old',b'new')
            for name in names: (root/name).write_bytes(before)
            (root/'target-old.md').write_text('Original reference\n')
            git('add','.');git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','base')
            git('mv','target-old.md','target-new.md');index=git('ls-files','-s','-z')
            with patch.object(sync,'git',side_effect=git):
                report=sync.worktree_lifecycle_scan()
                plans=[sync.lifecycle_link_repair_preview(root,report,n,'target-old.md','target-new.md') for n in names]
                approval=sync.graphify.fingerprint(sync.lifecycle_batch_plan(plans))
                def apply(): return sync.apply_lifecycle_link_batch(root,report,plans,approved_plan_digest=approval,exclusive_writer=True)
                def recover(): return sync.recover_lifecycle_link_batch(root,approved_plan_digest=approval,exclusive_writer=True)
                def state(): return [(root/n).read_bytes() for n in names]
                def die_after(point):
                    pid=os.fork()
                    if pid==0:
                        try:
                            original=getattr(sync,point)
                            def killed(*args,**kw):
                                result=original(*args,**kw)
                                if point=='_batch_replace' or args[1]['state']=='COMMITTED':
                                    os.kill(os.getpid(),signal.SIGKILL)
                                return result
                            with patch.object(sync,point,side_effect=killed): apply()
                        except BaseException: os._exit(91)
                        os._exit(92)
                    _,status=os.waitpid(pid,0)
                    self.assertTrue(os.WIFSIGNALED(status));self.assertEqual(os.WTERMSIG(status),signal.SIGKILL)
                with self.assertRaises(ValueError):
                    sync.apply_lifecycle_link_batch(root,report,plans,approved_plan_digest='bad',exclusive_writer=True)
                with self.assertRaises(ValueError):
                    sync.apply_lifecycle_link_batch(root,report,plans,approved_plan_digest=approval)
                with self.assertRaises(ValueError): sync.lifecycle_batch_plan([plans[0],plans[0]])
                # Stale preflight must leave both files untouched except the edit.
                (root/names[1]).write_bytes(before+b'external')
                with self.assertRaises(ValueError): apply()
                self.assertEqual(state(),[before,before+b'external'])
                (root/names[1]).write_bytes(before)
                # Kill a real child process after the first durable target write.
                die_after('_batch_replace');self.assertEqual(state(),[after,before])
                with self.assertRaisesRegex(RuntimeError,'Pending transaction'): apply()
                with self.assertRaises(ValueError):
                    sync.recover_lifecycle_link_batch(root,approved_plan_digest='bad',exclusive_writer=True)
                self.assertEqual(state(),[after,before])
                # Never overwrite an unknown external modification, even when
                # a different file is eligible for rollback.
                (root/names[1]).write_bytes(before+b'outside')
                with self.assertRaisesRegex(RuntimeError,'concurrent content preserved'): recover()
                self.assertEqual(state(),[after,before+b'outside'])
                (root/names[1]).write_bytes(before)
                self.assertEqual(recover()['status'],'ROLLED_BACK');self.assertEqual(state(),[before,before])
                self.assertEqual(recover()['status'],'NO_PENDING_TRANSACTION')
                # Inject a normal failure after writes and verify full rollback.
                with patch.object(sync,'verify_lifecycle_repairs_after',side_effect=ValueError('injected')):
                    with self.assertRaisesRegex(ValueError,'injected'): apply()
                self.assertEqual(state(),[before,before])
                # Kill after the durable COMMITTED marker, before cleanup.
                die_after('_batch_store');self.assertEqual(state(),[after,after])
                self.assertEqual(recover()['status'],'COMMITTED');self.assertEqual(state(),[after,after])
                self.assertEqual(apply(),{'status':'ALREADY_IN_EXPECTED_STATE','write_count':0})
                self.assertEqual(git('ls-files','-s','-z'),index)
                self.assertFalse((root/'.git/shelter-dlms-transaction/journal.json').exists())
                self.assertEqual((root/'target-new.md').read_text(),'Original reference\n')

    def test_lifecycle_batch_exclusive_lock_and_corrupt_journal(self):
        import os, subprocess
        from unittest.mock import patch
        if os.name!='posix': self.skipTest('POSIX lock fixture')
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            def git(*args): return subprocess.check_output(['git','-C',directory,*args])
            git('init','-q')
            with patch.object(sync,'git',side_effect=git):
                with sync._batch_lock(root,True) as journal:
                    with self.assertRaises(BlockingIOError):
                        with sync._batch_lock(root,True): pass
                    path=journal/'journal.json';path.write_text('{broken');path.chmod(0o600)
                with self.assertRaises(ValueError):
                    sync.recover_lifecycle_link_batch(root,approved_plan_digest='bad',exclusive_writer=True)
                self.assertEqual(path.read_text(),'{broken')

    def test_lifecycle_link_repair_rejects_modified_target_and_complex_link(self):
        import json
        import subprocess
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            def git(*args):
                return subprocess.check_output(['git','-C',directory,*args])
            git('init','-q');(root/'stages').mkdir()
            (root/'stages/DOCUMENT_SYNC.json').write_text(json.dumps(self.policy))
            (root/'guide.md').write_text('[Reference](old-target.md#anchor)\n')
            (root/'plain.md').write_text('[Reference](old-target.md)\n')
            (root/'old-target.md').write_text('Original\n')
            git('add','.');git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','baseline')
            git('mv','old-target.md','new-target.md')
            with patch.object(sync,'git',side_effect=git):
                report=sync.worktree_lifecycle_scan()
                with self.assertRaisesRegex(ValueError,'Complex Markdown'):
                    sync.lifecycle_link_repair_preview(root,report,'guide.md','old-target.md','new-target.md')
                (root/'new-target.md').write_text('Changed after rename\n')
                report=sync.worktree_lifecycle_scan()
                with self.assertRaisesRegex(ValueError,'not identical'):
                    sync.lifecycle_link_repair_preview(root,report,'plain.md','old-target.md','new-target.md')
                self.assertEqual((root/'plain.md').read_text(),'[Reference](old-target.md)\n')

    def test_lifecycle_dynamic_fallback_blob_layers_and_maintenance(self):
        import json, subprocess
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            def git(*args):
                return subprocess.check_output(['git','-C',directory,*args])
            git('init','-q');(root/'stages').mkdir();(root/'backend').mkdir()
            (root/'stages/DOCUMENT_SYNC.json').write_text(json.dumps(self.policy))
            (root/'backend/loader.py').write_text('import importlib\nimportlib.import_module(name)\n')
            (root/'backend/target.py').write_text('VALUE=1\n')
            (root/'a.md').write_text('Original\n')
            (root/'invalid.md').write_bytes(b'\xff')
            git('add','.');git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','baseline')
            (root/'a.md').write_text('Staged\n');git('add','a.md')
            (root/'a.md').write_text('Worktree\n')
            (root/'backend/target.py').write_text('VALUE=2\n')
            (root/'new.md').write_text('Untracked\n')
            before=git('status','--porcelain','-z')
            with patch.object(sync,'git',side_effect=git):
                report=sync.worktree_lifecycle_scan(changed_only=True)
                self.assertEqual(report['full_scan_reason'],'DYNAMIC_IMPORT_AMBIGUITY')
                self.assertIsNone(report['candidate_scope_paths'])
                self.assertEqual(report['source_dependency_leads']['dynamic_or_relative_import_leads'],[{'path':'backend/loader.py','line':2,'state':'UNKNOWN'}])
                layers=report['changed_markdown_blob_layers']
                self.assertEqual(layers['a.md']['head']['oid'],git('rev-parse','HEAD:a.md').decode().strip())
                self.assertEqual(layers['a.md']['index'][0]['oid'],git('rev-parse',':a.md').decode().strip())
                self.assertNotEqual(layers['a.md']['head']['oid'],layers['a.md']['index'][0]['oid'])
                self.assertEqual(layers['new.md'],{'head':None,'index':[]})
                summary=sync.lifecycle_maintenance_summary(report)
                self.assertEqual(summary['scan_status_counts']['UNREADABLE_OR_NONREGULAR'],1)
                self.assertEqual(summary['state'],'UNKNOWN');self.assertFalse(summary['authorizes_mutation'])
                self.assertEqual(summary['dynamic_import_lead_count'],1)
            cmd=[sys.executable,str(Path(sync.__file__).resolve()),'--lifecycle-scan','--lifecycle-changed','--lifecycle-maintenance']
            self.assertEqual(json.loads(subprocess.check_output(cmd,cwd=root)),summary)
            self.assertEqual(git('status','--porcelain','-z'),before)

    def test_lifecycle_invalid_policy_fails_closed(self):
        import copy
        sync.validate_lifecycle_policy(self.policy)
        for change in ({'protected':'ledger.json'},{'immutable':[None]}, {'groups':[self.policy['groups'][0]]*2}, {'groups':[{'id':'bad','document':'a.md','sources':'src/*'}]}):
            with self.subTest(change=change),self.assertRaises(ValueError):
                sync.validate_lifecycle_policy({**copy.deepcopy(self.policy),**change})

    def test_lifecycle_cache_capacity_prunes_without_changing_candidates(self):
        import json
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as directory,tempfile.TemporaryDirectory() as cachedir:
            root=Path(directory)
            for name in ('x.md','y.md','z.md'):
                (root/name).write_text('Same repeated text with no authority. '*5)
            paths=['x.md','y.md','z.md']
            expected=sync.lifecycle_candidates(root,paths,paths,self.policy)
            with patch.object(sync.LifecycleFeatureCache,'MAX_ENTRIES',1):
                first=sync.LifecycleFeatureCache(root,cachedir)
                self.assertEqual(sync.lifecycle_candidates(root,paths,paths,self.policy,feature_cache=first),expected)
                self.assertEqual(first.skipped_capacity,2);self.assertEqual(first.save(),'SAVED')
                second=sync.LifecycleFeatureCache(root,cachedir)
                self.assertEqual(sync.lifecycle_candidates(root,paths,paths,self.policy,feature_cache=second),expected)
                self.assertEqual((second.hits,second.misses,second.skipped_capacity),(1,2,2))
                self.assertEqual(second.save(),'UNCHANGED')
                payload=json.loads(second.path.read_bytes());self.assertEqual(len(payload['entries']),1)

    def test_lifecycle_name_status_parser_rejects_truncated_record(self):
        self.assertEqual(sync.name_status_records(b'R100\x00old name.md\x00new name.md\x00M\x00code.py\x00'),
                         [{'status':'R100','paths':['old name.md','new name.md']}, {'status':'M','paths':['code.py']}])
        for raw in (b'R100\x00old\x00',b'M\x00abc',b'?\x00path\x00'):
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                sync.name_status_records(raw)

    def test_initial_unknown_not_verified(self):
        self.assertEqual(self.report()["groups"][0]["state"], "UNKNOWN")
        self.assertEqual(self.report()["errors"], [])

    def test_changed_source_requires_review(self):
        report = self.report(dict(self.rows, **{"src/a.py": row("new")}))
        self.assertEqual(report["groups"][0]["state"], "STALE")
        self.assertTrue(report["errors"])

    def test_operational_review_advisory_does_not_certify_research(self):
        report = self.report(dict(self.rows, **{"src/a.py": row("new")}))
        original = list(report["errors"])
        self.assertEqual(sync.operational_errors(report), [])
        self.assertEqual(report["errors"], original)
        self.assertEqual(report["groups"][0]["state"], "STALE")
        report.update(graphify={"status": "fresh"}, graph_impact={}, protected_review=[])
        self.assertIn("final acceptance requires all managed documents reviewed",
                      sync.final_errors(report))

    def test_operational_integrity_failures_are_not_advisory(self):
        after = dict(self.rows, **{"src/a.py": row("new"), "frozen.json": row("changed")})
        report = self.report(after)
        report["errors"].extend(["critical document requires review: unknown",
                                 "registered source reference invalid",
                                 "Graphify index not fresh or verified prior snapshot",
                                 "non-generated deletion requires explicit safety review"])
        self.assertEqual(sync.operational_errors(report), [
            "protected evidence modified/deleted: frozen.json",
            "critical document requires review: unknown",
            "registered source reference invalid",
            "Graphify index not fresh or verified prior snapshot",
            "non-generated deletion requires explicit safety review"])

    def test_review_binds_both_hashes(self):
        after = dict(self.rows, **{"src/a.py": row("new")})
        receipt = {"a": {"source_fingerprint": sync.digest({"src/a.py": "new"}),
                         "document_blob": "doc", "reason": "checked content against change"}}
        self.assertEqual(self.report(after, receipt)["groups"][0]["state"], "CURRENT")
        after["a.md"] = row("different")
        self.assertEqual(self.report(after, receipt)["groups"][0]["state"], "STALE")

    def test_protection_and_orthogonal_generation(self):
        after = dict(self.rows)
        del after["ledger.json"]
        after["frozen.json"] = row("changed")
        report = self.report(after)
        self.assertEqual(len(report["errors"]), 2)
        generated = next(x for x in report["files"] if x["path"] == "graph/index.md")
        self.assertEqual(generated["generation"], "GENERATED")
        self.assertFalse(generated["auto_delete"])

    def test_relative_link_and_fenced_example(self):
        self.assertEqual(sync.local_links("a.md", "[ok](src/a.py)\n[bad](missing.py)\n~~~\n[x](no.py)\n~~~", self.rows),
                         [{"path": "a.md", "line": 2, "target": "missing.py"}])

    def test_repeatable_and_duplicate_candidate(self):
        after = dict(self.rows, **{"duplicate.md": row("doc")})
        first = self.report(after)
        self.assertEqual(first, self.report(after))
        self.assertEqual(first["duplicate_candidates"], [["a.md", "duplicate.md"]])

    def test_reference_symbol_and_line(self):
        content = "def target():\n    pass\n"
        self.assertIsNone(sync.check_reference({"symbol": "target", "line": 1}, content))
        self.assertEqual(sync.check_reference({"symbol": "target", "line": 2}, content), "line moved: target")
        self.assertEqual(sync.check_reference({"symbol": "absent"}, content), "symbol not found: absent")

    def test_bounded_graph_impact(self):
        with tempfile.TemporaryDirectory() as directory:
            index = Path(directory)
            (index / "modules").mkdir()
            seed = "backend/chat_semantic.py"
            key = hashlib.sha256(seed.encode()).hexdigest()[:16] + ".md"
            (index / "modules" / key).write_text("- in: \x60backend/chat_agent.py\x60 (calls)\n", encoding="utf-8")
            group = {"id": "semantic", "document": "a.md", "dependencies": ["backend/chat_agent.py"]}
            report = sync.graph_impacts(index, [seed], [group])
            self.assertEqual(report["possible_impacts"][0]["via"], ["backend/chat_agent.py"])
            self.assertIn("backend/chat_agent.py", report["missing_module_pages"])
            bounded = sync.graph_impacts(index, [seed], [group], max_nodes=1)
            self.assertTrue(bounded["truncated"])
            self.assertEqual(bounded["possible_impacts"], [])

    def test_active_state_ignores_historical_branch(self):
        text = ("- Active branch: improve/current\n- Active PR: 6\n- Active phase: N2\n"
                "- N2 gate: IN_PROGRESS\n- N3 state: NOT_STARTED\n- NF state: NOT_STARTED\n"
                "\n---\n- Active branch: obsolete\n- Active PR: 4\n")
        _, errors = sync.active_state(text, "improve/current", "6")
        self.assertEqual(errors, [])
        _, errors = sync.active_state(text, "other", "6")
        self.assertIn("active branch mismatch", errors)
        _, errors = sync.active_state(text.replace("N3 state: NOT_STARTED", "N3 state: IN_PROGRESS"))
        self.assertIn("N3/NF cannot start before N2 verification", errors)

    def test_user_authorized_early_n3_is_development_only(self):
        active = ("- Active branch: improve/current\n- Active PR: 6\n- Active phase: N3\n"
                  "- N2 gate: IN_PROGRESS\n- N3 state: IN_PROGRESS\n- NF state: NOT_STARTED\n"
                  "- N3 early-start authorization: USER_2026-11-29\n")
        state, errors = sync.active_state(active)
        self.assertEqual(errors, [])
        _, errors = sync.active_state(active.replace("NF state: NOT_STARTED", "NF state: IN_PROGRESS"))
        self.assertTrue(errors)
        _, errors = sync.active_state(active.replace("USER_2026-11-29", "UNKNOWN"))
        self.assertTrue(errors)
        report = {"active_state": state, "graphify": {"status": "fresh"}, "pending": [],
                  "unmapped_changed_source": [], "graph_impact": {}, "protected_review": []}
        self.assertIn("final acceptance requires N2 verification; early N3 start is not acceptance", sync.final_errors(report))
        self.assertIn("final acceptance requires N3 verification", sync.final_errors(report))

    def test_final_gate_rejects_unreviewed_documents_and_prior_graph(self):
        report = {"graphify": {"status": "prior_graph_only"}, "pending": [{"id": "a"}],
                  "unmapped_changed_source": [], "graph_impact": {}, "protected_review": []}
        self.assertEqual(len(sync.final_errors(report)), 2)
        report["graphify"]["status"] = "fresh"
        report["pending"] = []
        self.assertEqual(sync.final_errors(report), [])

    def test_literal_endpoint(self):
        content = "@app.get('/api/animals')\ndef animals():\n    pass\n"
        self.assertIsNone(sync.check_reference({"endpoint": "/api/animals", "method": "GET"}, content))
        self.assertIn("not found", sync.check_reference({"endpoint": "/api/animals", "method": "POST"}, content))

    def test_coverage_and_protected_review_required(self):
        report = {"graphify": {"status": "fresh"}, "pending": [],
                  "unmapped_changed_source": ["a"], "graph_impact": {"truncated": True},
                  "protected_review": [{"reviewed": False}]}
        self.assertEqual(len(sync.final_errors(report)), 2)
        report["coverage_reviewed"] = True
        report["protected_review"][0]["reviewed"] = True
        self.assertEqual(sync.final_errors(report), [])

    def test_pending_acknowledgement_is_not_acceptance(self):
        after = dict(self.rows, **{"src/a.py": row("new")})
        receipt = {"a": {"source_fingerprint": sync.digest({"src/a.py": "new"}),
                         "document_blob": "doc", "status": "pending",
                         "reason": "review outstanding"}}
        report = self.report(after, receipt)
        self.assertEqual(report["groups"][0]["state"], "STALE")
        self.assertTrue(report["pending"][0]["acknowledged_pending"])
        self.assertEqual(report["errors"], [])
        after["src/a.py"] = row("different")
        self.assertTrue(self.report(after, receipt)["errors"])

    def test_protect_bootstrap_even_when_pr_base_lacks_path(self):
        after = dict(self.rows)
        del after["frozen.json"]
        comparison = dict(after)
        report = sync.evaluate("head", "base", self.policy, {}, after, self.rows, comparison)
        self.assertIn("protected evidence modified/deleted: frozen.json", report["errors"])

    def test_append_only_intermediate_evidence_cannot_be_rewritten(self):
        self.assertEqual(sync.append_only_errors([("a", b"old"), ("b", b"old new"), ("c", b"old new more")]), [])
        self.assertTrue(sync.append_only_errors([("a", b"old"), ("b", b"old evidence"), ("c", b"old fake")]))
        self.assertTrue(sync.append_only_errors([("a", b"old"), ("b", None)]))

    def test_duplicate_active_field_rejected(self):
        text = "- Active branch: old\n- Active branch: current\n"
        _, errors = sync.active_state(text, "current")
        self.assertIn("duplicate active checkpoint field: Active branch", errors)


class TrackedIgnoredGuardTest(unittest.TestCase):
    def test_real_index_force_add_and_historical_retention(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def git(*args):
                return subprocess.check_output(["git", "-C", directory, *args],
                                               stderr=subprocess.STDOUT)

            git("init", "-q")
            git("config", "user.name", "fixture")
            git("config", "user.email", "fixture@example.invalid")
            (root / ".gitignore").write_text("*.cache\n!keep.cache\nfrontend/.evidence/\n")
            (root / "old.cache").write_text("history")
            (root / "keep.cache").write_text("required")
            git("add", "-f", ".gitignore", "old.cache", "keep.cache")
            git("commit", "-qm", "baseline")
            base = git("rev-parse", "HEAD").decode().strip()
            self.assertEqual(sync.tracked_ignored_report(base, git),
                             {"newly_tracked_ignored": [], "existing_tracked_ignored": ["old.cache"],
                              "auto_delete": False})
            artifact = root / "frontend/.evidence/shot.png"
            artifact.parent.mkdir(parents=True)
            artifact.write_bytes(b"fixture")
            (root / "new\ncache.cache").write_text("new")
            git("add", "-f", "frontend/.evidence/shot.png", "new\ncache.cache")
            report = sync.tracked_ignored_report(base, git)
            self.assertEqual(report["newly_tracked_ignored"],
                             ["frontend/.evidence/shot.png", "new\ncache.cache"])
            self.assertEqual(report["existing_tracked_ignored"], ["old.cache"])
            self.assertFalse(report["auto_delete"])
            self.assertTrue(artifact.exists())
            self.assertEqual((root / "old.cache").read_text(), "history")
            git("reset", "-q", "HEAD", "--", "frontend/.evidence/shot.png", "new\ncache.cache")
            self.assertEqual(sync.tracked_ignored_report(base, git)["newly_tracked_ignored"], [])
            with self.assertRaises(subprocess.CalledProcessError):
                sync.tracked_ignored_report("no-such-commit", git)


if __name__ == "__main__":
    unittest.main()
