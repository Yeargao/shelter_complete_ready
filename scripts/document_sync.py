"""Deterministic document impact and lifecycle audit. No LLM or graph.json reads."""
import argparse
import base64
from contextlib import contextmanager
import ast
import fnmatch
import hashlib
import json
import os
import tempfile
import posixpath
import re
import subprocess
import stat
from collections import defaultdict, deque
from pathlib import Path
from urllib.parse import unquote

import document_governance as governance
import graphify_retrieval as graphify
from build_graphify_index import python_import_leads

POLICY = "stages/DOCUMENT_SYNC.json"
RECEIPTS = "stages/DOCUMENT_REVIEWS.json"


def git(*args):
    return graphify.git(*args)


def tracked_ignored_report(base, git_call=git):
    """Compare indexed ignored paths against a pinned baseline; never mutate files.

    Use repository .gitignore files only; user/global excludes are not policy.
    Existing tracked ignored history is reported separately, never deleted.
    """
    baseline = set(git_call("ls-tree", "-r", "--name-only", "-z", base).split(b"\0")) - {b""}
    ignored = set(git_call("ls-files", "-ci", "--exclude-per-directory=.gitignore", "-z").split(b"\0")) - {b""}
    return {"newly_tracked_ignored": sorted(os.fsdecode(p) for p in ignored - baseline),
            "existing_tracked_ignored": sorted(os.fsdecode(p) for p in ignored & baseline),
            "auto_delete": False}


def tree(revision):
    result = {}
    for line in git("ls-tree", "-r", "-z", revision).split(b"\0"):
        if line:
            info, name = line.split(b"\t", 1)
            mode, kind, sha = info.decode("ascii").split()
            result[name.decode("utf-8")] = (mode, kind, sha)
    return result


def blob(revision, path, rows):
    if path not in rows or rows[path][:2] not in (("100644", "blob"), ("100755", "blob")):
        raise ValueError("Not a regular tracked file: " + path)
    return git("show", revision + ":" + path).decode("utf-8-sig")


def matches(path, patterns):
    return any(fnmatch.fnmatchcase(path, pattern) for pattern in patterns)


def duplicate_groups(by_digest):
    return sorted(sorted(paths) for paths in by_digest.values() if len(paths) > 1)


LIFECYCLE_MAX_BYTES = 2 * 1024 * 1024


def lifecycle_bytes(root, name):
    """Bounded regular-file read; never follow a symlink or escape the root."""
    path = Path(name)
    target = root / path
    if path.is_absolute() or '..' in path.parts or target.resolve(strict=True) != target or not target.is_file():
        raise ValueError('nonregular or symlink path')
    with target.open('rb') as stream:
        data = stream.read(LIFECYCLE_MAX_BYTES + 1)
    if len(data) > LIFECYCLE_MAX_BYTES:
        raise OverflowError('size limit')
    return data


def lifecycle_file_digest(root, path):
    try:
        return hashlib.sha256(lifecycle_bytes(root, path)).hexdigest()
    except (OSError, RuntimeError, ValueError, OverflowError):
        return None


def inbound_paths(edges, seeds):
    """Deterministic transitive positive leads; cycles terminate, not absence proof."""
    reverse = defaultdict(set)
    for source, target in edges:
        reverse[target].add(source)
    paths = {p: [p] for p in sorted(set(seeds))}
    queue = deque(paths)
    while queue:
        target = queue.popleft()
        for source in sorted(reverse[target]):
            if source not in paths:
                paths[source] = [*paths[target], source]
                queue.append(source)
    return paths


def lifecycle_source_leads(root, paths, changed):
    """Reuse the Graphify publisher's bounded AST import locator, not a new index."""
    selected = sorted(p for p in paths if p.endswith('.py') and graphify.eligible(p))
    fingerprints, parsed, unknown, dynamic = {}, {}, [], []
    for path in selected:
        try:
            data = lifecycle_bytes(root, path)
            fingerprints[path] = hashlib.sha256(data).hexdigest()
            content = data.decode('utf-8-sig')
            syntax = ast.parse(content, filename=path)
            for node in ast.walk(syntax):
                # Positive ambiguity leads only; aliases and other dynamic
                # loaders may escape this heuristic, so never certify absence.
                if (isinstance(node, ast.ImportFrom) and node.level
                        or isinstance(node, ast.Call) and (
                            isinstance(node.func, ast.Name) and node.func.id in ('__import__', 'import_module')
                            or isinstance(node.func, ast.Attribute) and node.func.attr in ('import_module', 'exec_module', 'spec_from_file_location'))):
                    dynamic.append({'path':path,'line':node.lineno,'state':'UNKNOWN'})
            parsed[path] = content
        except (OSError, RuntimeError, UnicodeError, ValueError, OverflowError, SyntaxError):
            fingerprints.setdefault(path, None)
            unknown.append(path)
    leads = python_import_leads(None, selected, source_text=parsed)
    edges = sorted({(source, target, line) for source, items in leads.items()
                    for direction,target,_,line in items if direction=='out'})
    consumers = inbound_paths(((source,target) for source,target,_ in edges), changed)
    return {'fingerprints':fingerprints,'unknown_paths':unknown,
            'consumer_paths':{p:v for p,v in consumers.items() if len(v)>1},
            'import_leads':[{'source':s,'target':t,'line':line} for s,t,line in edges
                            if s in consumers or t in consumers],
            'dynamic_or_relative_import_leads':sorted(dynamic,key=lambda x:(x['path'],x['line'])),
            'dependency_review_verified':False}


def markdown_lifecycle_features(name, text):
    """Path-dependent lexical leads; cache only these non-authoritative features."""
    normalized = re.sub(r'\s+', ' ', text).strip()
    links = [{'path': name, 'line': number, 'target': target}
             for number, target in relative_link_targets(name, text)]
    ids, blocks = [], []
    lines = text.splitlines()
    first = None
    for number, line in enumerate([*lines, ''], 1):
        match = re.match(r'^\s*\|\s*([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+|T[0-9]{2,})\s*\|', line)
        if match:
            ids.append([match.group(1), number])
        if line.strip():
            if first is None:
                first = number
        elif first is not None:
            block = '\n'.join(lines[first-1:number-1])
            if len(block) >= 80:
                blocks.append([hashlib.sha256(block.encode('utf-8')).hexdigest(), first, number-1])
            first = None
    return {'links': links, 'ids': ids, 'blocks': blocks,
            'shingles': {normalized[i:i+5] for i in range(len(normalized)-4)}}


class LifecycleFeatureCache:
    """Opt-in, disposable lexical cache in an external caller-owned directory.

    All source bytes are still read and hashed; policy and Git scope are never
    cached. A checksum detects accidental corruption, not malicious cache edits.
    Cached reports are advisory and cannot be used to validate review plans.
    """
    VERSION = 'dlms-lexical-cache/v1'
    MAX_BYTES = 32 * 1024 * 1024
    MAX_ENTRIES = 4096

    def __init__(self, root, directory):
        root = Path(root).resolve()
        directory = Path(directory).absolute()
        if (directory.resolve(strict=True) != directory or not directory.is_dir()
                or directory == root or root in directory.parents):
            raise ValueError('Lifecycle cache requires an existing external non-symlink directory')
        self.root_key = hashlib.sha256(str(root).encode()).hexdigest()
        self.path = directory / ('shelter-dlms-' + self.root_key + '.json')
        # Include extractor implementation in the key: a code update cannot
        # silently reuse an older feature format or parsing policy.
        self.extractor = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        self.old, self.new = {}, {}
        self.hits = self.misses = self.excluded = 0
        self.retained_bytes = self.skipped_capacity = 0
        self.status = 'EMPTY'
        self.writable = True
        if self.path.exists() or self.path.is_symlink():
            try:
                if self.path.is_symlink() or not self.path.is_file():
                    raise ValueError('Nonregular cache')
                with self.path.open('rb') as stream:
                    raw = stream.read(self.MAX_BYTES + 1)
                if len(raw) > self.MAX_BYTES:
                    raise ValueError('Cache exceeds size limit')
                payload = json.loads(raw)
                if (not isinstance(payload, dict) or payload.get('version') != self.VERSION
                        or payload.get('root_key') != self.root_key):
                    raise ValueError('Unrecognized cache; not overwritten')
                entries = payload['entries']
                if not isinstance(entries, dict) or len(entries)>self.MAX_ENTRIES or graphify.fingerprint(entries) != payload['entries_digest']:
                    raise ValueError('Cache checksum mismatch')
                if payload.get('extractor') == self.extractor:
                    self.old = entries
                    self.status = 'LOADED'
                else:
                    self.status = 'EXTRACTOR_CHANGED'
            except (OSError, ValueError, TypeError, KeyError, UnicodeError, RecursionError):
                # Do not overwrite an existing unrelated or corrupt file.
                # The current scan can still return uncached results.
                self.status = 'INVALID_IGNORED'
                self.writable = False

    def features(self, name, digest, text):
        record = self.old.get(name)
        if (isinstance(record, dict) and record.get('sha256') == digest
                and self.valid_features(name, record.get('features'))):
            self.hits += 1
            features = record['features']
        else:
            self.misses += 1
            features = markdown_lifecycle_features(name, text)
            features['shingles'] = sorted(features['shingles'])
        record = {'sha256': digest, 'features': features}
        estimate = len(json.dumps({name:record},ensure_ascii=False,separators=(',',':')).encode())
        if len(self.new)<self.MAX_ENTRIES and self.retained_bytes+estimate<=max(0,self.MAX_BYTES-4096):
            self.new[name] = record
            self.retained_bytes += estimate
        else:
            self.skipped_capacity += 1
        return features

    @staticmethod
    def valid_features(name, value):
        # Treat malformed local cache data as a miss, never as executable input.
        if not isinstance(value, dict) or set(value) != {'links', 'ids', 'blocks', 'shingles'}:
            return False
        if not all(isinstance(v, list) for v in value.values()):
            return False
        return (all(isinstance(x, str) and len(x)==5 for x in value['shingles'])
                and all(isinstance(x, dict) and set(x)=={'path','line','target'}
                        and x['path']==name and type(x['line']) is int and x['line']>0
                        and isinstance(x['target'],str) for x in value['links'])
                and all(isinstance(x,list) and len(x)==2 and isinstance(x[0],str)
                        and type(x[1]) is int and x[1]>0 for x in value['ids'])
                and all(isinstance(x,list) and len(x)==3 and isinstance(x[0],str)
                        and re.fullmatch(r'[a-f0-9]{64}',x[0]) and type(x[1]) is int
                        and type(x[2]) is int and 0<x[1]<=x[2] for x in value['blocks']))

    def save(self):
        if not self.writable:
            return 'NOT_WRITTEN_INVALID_CACHE'
        if self.status=='LOADED' and self.old==self.new:
            return 'UNCHANGED'
        payload = {'version': self.VERSION, 'root_key': self.root_key,
                   'extractor': self.extractor, 'entries': self.new,
                   'entries_digest': graphify.fingerprint(self.new)}
        raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(',',':')).encode()
        if len(raw) > self.MAX_BYTES:
            return 'NOT_WRITTEN_SIZE_LIMIT'
        # Only the derived cache is written. Use a private temp file and atomic
        # replacement in the caller-owned directory; no repository writes.
        temp = None
        try:
            with tempfile.NamedTemporaryFile(dir=self.path.parent, prefix='.shelter-dlms-', delete=False) as stream:
                temp = Path(stream.name)
                stream.write(raw)
                stream.flush()
                os.fsync(stream.fileno())
            if self.path.is_symlink() or (self.path.exists() and not self.path.is_file()):
                return 'NOT_WRITTEN_NONREGULAR_CACHE'
            os.replace(temp, self.path)
            return 'SAVED'
        except OSError:
            return 'NOT_WRITTEN_IO_ERROR'
        finally:
            if temp is not None:
                try:
                    temp.unlink(missing_ok=True)
                except OSError:
                    pass  # A cache-temp cleanup failure does not justify repo writes.


def lifecycle_candidates(root, paths, tracked, policy, *, candidate_paths=None, feature_cache=None):
    """Read-only worktree Markdown candidates, not lifecycle authorization.

    Existing policy is the sole role/protection map. Hashes and lexical
    similarity provide positive leads only; no content is emitted or deleted.
    Unknown, missing and nonregular paths remain unknown. The 2 MiB scan cap
    and 0.80 character-shingle threshold are advisory initial values.
    """
    root = Path(root).resolve()
    authorities = {group['document'] for group in policy['groups']}
    tracked = set(tracked)
    entries, exact, shingles, paragraphs = [], {}, {}, {}
    links, id_occurrences = [], {}
    candidate_paths = None if candidate_paths is None else set(candidate_paths)
    for name in sorted(set(paths)):
        if not name.lower().endswith('.md'):
            continue
        path = Path(name)
        entry = {'path': name, 'tracked': name in tracked,
                 'declared_authority': name in authorities,
                 'historical': matches(name, policy['historical']),
                 'generated': matches(name, policy['generated']),
                 'protected': matches(name, policy['protected']),
                 'immutable': matches(name, policy['immutable']),
                 'append_only': matches(name, policy.get('append_only', [])),
                 'state': 'UNKNOWN', 'auto_delete': False, 'sha256': None}
        entries.append(entry)
        if entry['generated']:
            entry['scan_status'] = 'GENERATED_EXCLUDED'
            continue
        try:
            data = lifecycle_bytes(root, name)
            entry['sha256'] = hashlib.sha256(data).hexdigest()
            exact.setdefault(entry['sha256'], []).append(name)
            text = data.decode('utf-8-sig')
        except OverflowError:
            entry['scan_status'] = 'SIZE_LIMIT'
            continue
        except (OSError, RuntimeError, UnicodeError, ValueError):
            entry['scan_status'] = 'UNREADABLE_OR_NONREGULAR'
            continue
        entry['scan_status'] = 'SCANNED'
        # Protected evidence stays in transient memory, not the optional cache.
        if feature_cache is not None and not any(entry[flag] for flag in ('protected','immutable','append_only','historical')):
            features = feature_cache.features(name, entry['sha256'], text)
        else:
            if feature_cache is not None:
                feature_cache.excluded += 1
            features = markdown_lifecycle_features(name, text)
        links.extend(features['links'])
        for key, number in features['ids']:
            id_occurrences.setdefault(key, []).append({'path': name, 'line': number})
        for key, first, last in features['blocks']:
            paragraphs.setdefault(key, []).append({'path': name, 'start_line': first, 'end_line': last})
        if features['shingles']:
            shingles[name] = set(features['shingles'])
    # Follow inbound relative Markdown references transitively. A cycle or
    # a missing target cannot authorize deletion, nor prove complete coverage.
    link_paths = {}
    if candidate_paths is not None:
        link_paths = inbound_paths(((link['path'],link['target']) for link in links),candidate_paths)
        candidate_paths.update(link_paths)
    def in_scope(names):
        return candidate_paths is None or bool(candidate_paths.intersection(names))
    near = []
    considered = size_pruned = intersections = 0
    digests = {entry['path']: entry['sha256'] for entry in entries}
    shingle_items = list(shingles.items())
    for i, (left, a) in enumerate(shingle_items):
        for right, b in shingle_items[i+1:]:
            if not in_scope((left, right)) or digests[left] == digests[right]:
                continue
            considered += 1
            # Jaccard <= min(size)/max(size); exact integer threshold test.
            if min(len(a),len(b))*5 < max(len(a),len(b))*4:
                size_pruned += 1
                continue
            intersections += 1
            intersection = len(a & b)
            similarity = intersection / (len(a) + len(b) - intersection)
            if similarity >= 0.80:
                near.append({'paths': [left, right], 'similarity': round(similarity, 6),
                             'state': 'UNKNOWN', 'auto_delete': False})
    return {'mode': 'read_only_worktree_markdown_candidates', 'entries': entries,
            'exact_duplicate_candidates': [g for g in duplicate_groups(exact) if in_scope(g)],
            'near_duplicate_candidates': near,
            'exact_text_block_candidates': [{'sha256': key, 'locations': locations,
                'state': 'UNKNOWN', 'auto_delete': False} for key, locations in sorted(paragraphs.items())
                if len({loc['path'] for loc in locations}) > 1 and in_scope(loc['path'] for loc in locations)],
            'relative_link_leads': [link for link in links if in_scope((link['path'],link['target']))],
            'requirement_like_id_candidates': [{'id': key, 'locations': locations, 'state': 'UNKNOWN'}
                for key, locations in sorted(id_occurrences.items())
                if len({loc['path'] for loc in locations}) > 1 and in_scope(loc['path'] for loc in locations)],
            'candidate_scope_paths': None if candidate_paths is None else sorted(candidate_paths),
            'transitive_link_consumer_paths': {p:v for p,v in link_paths.items() if len(v)>1},
            'comparison_stats': {'considered_nonidentical_pairs':considered, 'size_pruned_pairs':size_pruned,
                                 'shingle_intersections':intersections},
            'similarity': {'method': 'character_5_shingle_jaccard', 'threshold': 0.80,
                           'minimum_exact_block_characters': 80, 'max_file_bytes': 2*1024*1024},
            'semantic_review_verified': False, 'dependency_review_verified': False,
            'authorizes_mutation': False}


def name_status_records(raw):
    """Parse Git --name-status -z, preserving old/new paths on rename/copy."""
    parts = raw.decode('utf-8').split('\0')
    if parts[-1] != '':
        raise ValueError('Incomplete Git name-status output')
    parts.pop()
    records = []
    i = 0
    while i < len(parts):
        status = parts[i]
        width = 2 if status.startswith(('R','C')) else 1
        if not re.fullmatch(r'[ACDMRTUXB][0-9]*',status) or i+width >= len(parts):
            raise ValueError('Invalid Git name-status output')
        records.append({'status': status, 'paths': parts[i+1:i+width+1]})
        i += width+1
    return records


def lifecycle_git_scope(root):
    """Record HEAD, index identity and name-status; not a Git history audit."""
    def at_root(*args):
        return git('--no-optional-locks','-C',str(root),*args)
    probe = subprocess.run(['git','-C',str(root),'rev-parse','--verify','-q','HEAD^{commit}'],
                           capture_output=True,check=False)
    if probe.returncode not in (0,1):
        raise ValueError('Cannot resolve Git HEAD')
    return {'head': probe.stdout.decode('ascii').strip() if probe.returncode==0 else None,
            'index_digest': hashlib.sha256(at_root('ls-files','-s','-z')).hexdigest(),
            'staged': name_status_records(at_root('diff','--cached','--no-ext-diff','--name-status','-z','-M','--')),
            'unstaged': name_status_records(at_root('diff','--no-ext-diff','--name-status','-z','-M','--')),
            'untracked': sorted({p.decode('utf-8') for p in at_root('ls-files','-z','--others','--exclude-standard').split(b'\0') if p}),
            'unmerged': bool(at_root('ls-files','-u','-z'))}


def lifecycle_changed_blob_layers(root, scope, changed):
    """Observe HEAD/index blob IDs and modes; no historical content claims."""
    names = {p for p in changed if p.lower().endswith('.md')}
    result = {p:{'head':None,'index':[]} for p in sorted(names)}
    if not names:
        return result
    def at_root(*args):
        return git('--no-optional-locks','-C',str(root),*args)
    if scope['head']:
        for row in at_root('ls-tree','-r','-z',scope['head']).split(b'\0'):
            if row:
                info, name = row.split(b'\t',1)
                path = name.decode('utf-8')
                if path in names:
                    mode, kind, oid = info.decode('ascii').split()
                    result[path]['head'] = {'mode':mode,'kind':kind,'oid':oid}
    for row in at_root('ls-files','-s','-z').split(b'\0'):
        if row:
            info, name = row.split(b'\t',1)
            path = name.decode('utf-8')
            if path in names:
                mode, oid, stage = info.decode('ascii').split()
                result[path]['index'].append({'mode':mode,'oid':oid,'stage':int(stage)})
    return result


def validate_lifecycle_policy(policy):
    """Reject malformed role maps rather than interpreting strings as patterns."""
    def patterns(values):
        return isinstance(values,list) and all(isinstance(v,str) and bool(v.strip()) for v in values)
    if not isinstance(policy,dict) or not isinstance(policy.get('groups'),list):
        raise ValueError('Invalid lifecycle policy groups')
    for flag in ('generated','historical','protected','immutable','append_only'):
        if not patterns(policy.get(flag, [])) or (flag!='append_only' and flag not in policy):
            raise ValueError('Invalid lifecycle policy patterns: '+flag)
    ids=set()
    for group in policy['groups']:
        if (not isinstance(group,dict) or not isinstance(group.get('id'),str) or not group['id'].strip()
                or group['id'] in ids or not isinstance(group.get('document'),str) or not group['document'].strip()
                or not patterns(group.get('sources')) or not patterns(group.get('authorities',[]))
                or not patterns(group.get('tests',[]))):
            raise ValueError('Invalid lifecycle policy group')
        ids.add(group['id'])


def worktree_lifecycle_scan(*, changed_only=False, cache_dir=None):
    root = Path(git('rev-parse', '--show-toplevel').decode().strip()).resolve()
    policy_path = root / POLICY
    if policy_path.resolve(strict=True) != policy_path or not policy_path.is_file():
        raise ValueError('Nonregular policy path')
    policy_bytes = policy_path.read_bytes()
    policy = json.loads(policy_bytes)
    validate_lifecycle_policy(policy)
    feature_cache = LifecycleFeatureCache(root, cache_dir) if cache_dir is not None else None
    def at_root(*args):
        return git('--no-optional-locks','-C',str(root),*args)
    def paths(*args):
        return {part.decode('utf-8') for part in at_root('ls-files', '-z', *args).split(b'\0') if part}
    before=lifecycle_git_scope(root)
    tracked = paths('--cached')
    untracked = set(before['untracked'])
    changed = untracked | {path for layer in ('staged','unstaged')
                          for record in before[layer] for path in record['paths']}
    layers=lifecycle_changed_blob_layers(root,before,changed)
    all_paths=tracked | untracked | changed
    source_leads=lifecycle_source_leads(root, all_paths, changed)
    source_scope=changed | set(source_leads['consumer_paths'])
    group_leads=[]
    for group in policy['groups']:
        patterns=[group['document'],*group['sources'],*group.get('authorities',[]),*group.get('tests',[])]
        hits=sorted(path for path in source_scope if matches(path,patterns))
        if hits:
            group_leads.append({'id':group['id'],'document':group['document'],'paths':hits,'state':'UNKNOWN'})
    covered={path for group in group_leads for path in group['paths']}
    scope=source_scope | {g['document'] for g in group_leads}
    contract_leads={}
    if policy.get('governance_shadow'):
        try:
            contracts=governance.catalogue(policy,all_paths)
            contract_leads=governance.dependency_paths(contracts,{key for key,c in contracts.items()
                                                                  if c['source'] in source_scope})
            affected_groups={gid for key in contract_leads for gid in contracts[key]['groups']}
            scope.update(g['document'] for g in policy['groups'] if g['id'] in affected_groups)
        except (KeyError,ValueError,TypeError):
            contract_leads=None
    # With no commit, a policy change or unmerged paths, do not pretend
    # incremental scope is complete. No fresh Graphify proof is asserted.
    full_reason=None
    if changed_only:
        if before['head'] is None:
            full_reason='NO_HEAD'
        elif before['unmerged']:
            full_reason='UNMERGED_INDEX'
        elif POLICY in changed:
            full_reason='POLICY_CHANGED'
        elif contract_leads is None:
            full_reason='INVALID_CONTRACT_CATALOGUE'
        elif source_leads['dynamic_or_relative_import_leads'] and any(p.endswith('.py') for p in changed):
            full_reason='DYNAMIC_IMPORT_AMBIGUITY'
    report=lifecycle_candidates(root, all_paths, tracked, policy,
                                candidate_paths=scope if changed_only and not full_reason else None, feature_cache=feature_cache)
    after=lifecycle_git_scope(root)
    # Recheck the actual bounded content as well as status. This is a read-only
    # snapshot check, not a filesystem transaction or a permission to mutate.
    fingerprints={e['path']:e['sha256'] for e in report['entries'] if not e['generated']}
    fingerprints.update(source_leads['fingerprints'])
    fingerprints[POLICY]=hashlib.sha256(policy_bytes).hexdigest()
    content_unchanged=all(lifecycle_file_digest(root,path)==expected for path,expected in fingerprints.items())
    report['scope_status_unchanged_during_scan']=before==after
    report['scope_content_unchanged_during_scan']=content_unchanged
    report['snapshot_digest']=graphify.fingerprint({'git':before,'files':fingerprints})
    report['snapshot_fingerprints']=fingerprints
    report['snapshot_unverified_paths']=sorted(p for p,d in fingerprints.items() if d is None)
    report['source_dependency_leads']=source_leads
    report['declared_contract_consumer_paths']=contract_leads
    report['git_change_scope']=before
    report['changed_markdown_blob_layers']=layers
    report['git_layer_content_verified']=False
    report['declared_group_leads']=group_leads
    report['unmapped_changed_source_leads']=sorted(p for p in changed-covered if graphify.eligible(p))
    report['changed_only_requested']=changed_only
    report['full_scan_reason']=full_reason
    report['policy_sha256'] = hashlib.sha256(policy_bytes).hexdigest()
    report['worktree_content_only'] = True
    report['git_history_verified'] = False
    report['incremental_cache_used'] = bool(feature_cache and feature_cache.hits)
    if feature_cache is not None:
        report['lexical_cache'] = {'status': feature_cache.status, 'hits': feature_cache.hits,
                                   'misses': feature_cache.misses, 'protected_or_historical_excluded':feature_cache.excluded,
                                   'write_status': feature_cache.save() if before==after and content_unchanged
                                   else 'NOT_WRITTEN_CHANGED_SNAPSHOT',
                                   'capacity_skipped':feature_cache.skipped_capacity,
                                   'non_authoritative': True}
    return report


def lifecycle_maintenance_summary(report):
    """Compact advisory projection of the existing report, not another index."""
    counts = defaultdict(int)
    for entry in report['entries']:
        counts[entry['scan_status']] += 1
    return {'mode':'read_only_lifecycle_maintenance',
            'snapshot_digest':report['snapshot_digest'],
            'observed_snapshot_unchanged':bool(report['scope_status_unchanged_during_scan'] and report['scope_content_unchanged_during_scan']),
            'scan_status_counts':dict(sorted(counts.items())),
            'candidate_counts':{k:len(report[k]) for k in ('exact_duplicate_candidates','near_duplicate_candidates','exact_text_block_candidates','requirement_like_id_candidates')},
            'changed_only_requested':report['changed_only_requested'],
            'full_scan_reason':report['full_scan_reason'],
            'unknown_source_count':len(report['source_dependency_leads']['unknown_paths']),
            'dynamic_import_lead_count':len(report['source_dependency_leads']['dynamic_or_relative_import_leads']),
            'unverified_snapshot_path_count':len(report['snapshot_unverified_paths']),
            'state':'UNKNOWN','semantic_review_verified':False,'dependency_review_verified':False,
            'authorizes_mutation':False,'next_action':'Review candidates and actual source; run existing document/Graphify checks separately.'}


LIFECYCLE_REVIEW_VERSION = 'dlms-review/v1'
LIFECYCLE_PAIR_CLASSIFICATIONS = frozenset(('DUPLICATE','DISTINCT','CONFLICT','UNKNOWN'))


def lifecycle_candidate_pairs(report):
    from itertools import combinations
    candidates = set()
    for group in report['exact_duplicate_candidates']:
        candidates.update(combinations(sorted(group),2))
    candidates.update(tuple(sorted(pair['paths'])) for pair in report['near_duplicate_candidates'])
    for block in report['exact_text_block_candidates']:
        candidates.update(combinations(sorted({loc['path'] for loc in block['locations']}),2))
    return candidates


def verify_lifecycle_snapshot(root, report):
    if ('lexical_cache' in report or not report.get('scope_status_unchanged_during_scan')
            or not report.get('scope_content_unchanged_during_scan')):
        raise ValueError('Lifecycle review requires an uncached unchanged scan')
    if any(lifecycle_file_digest(root,p)!=expected for p,expected in report['snapshot_fingerprints'].items()):
        raise ValueError('Lifecycle snapshot content changed; rescan and review again')
    if lifecycle_git_scope(root)!=report['git_change_scope']:
        raise ValueError('Lifecycle snapshot Git scope changed; rescan and review again')


def lifecycle_review_plan(root, report, proposal):
    """Validate structured semantic *proposals* against source evidence.

    The classification is untrusted advice. Even exact duplicates can have
    distinct roles and dependencies. This function never writes, merges,
    retires, generates receipts, or grants any mutation authorization.
    """
    root = Path(root).resolve()
    if (not isinstance(proposal,dict) or set(proposal)!={'version','snapshot_digest','reviews'}
            or proposal['version']!=LIFECYCLE_REVIEW_VERSION):
        raise ValueError('Invalid lifecycle review schema')
    if (not report.get('scope_status_unchanged_during_scan') or not report.get('scope_content_unchanged_during_scan')
            or proposal['snapshot_digest']!=report.get('snapshot_digest')):
        raise ValueError('Lifecycle snapshot changed; rescan and review again')
    verify_lifecycle_snapshot(root, report)
    candidates = lifecycle_candidate_pairs(report)
    entries = {e['path']:e for e in report['entries']}
    reviews = proposal['reviews']
    if not isinstance(reviews,list) or len(reviews)>100:
        raise ValueError('Invalid lifecycle reviews or review limit exceeded')
    validated, seen = [], set()
    for review in reviews:
        if (not isinstance(review,dict) or set(review)!={'paths','classification','evidence','preferred_authority'}
                or not isinstance(review['paths'],list) or len(review['paths'])!=2
                or not all(isinstance(p,str) for p in review['paths'])
                or not isinstance(review['classification'],str)
                or review['classification'] not in LIFECYCLE_PAIR_CLASSIFICATIONS):
            raise ValueError('Invalid lifecycle review entry')
        pair = tuple(sorted(review['paths']))
        if pair not in candidates or pair in seen:
            raise ValueError('Review is not a unique scanned candidate pair')
        seen.add(pair)
        preferred=review['preferred_authority']
        if (preferred is not None and (not isinstance(preferred,str) or preferred not in pair)) or (
                review['classification']!='DUPLICATE' and preferred is not None):
            raise ValueError('Invalid proposed authority')
        if any(entries[p]['scan_status']!='SCANNED' or entries[p]['sha256'] is None for p in pair):
            raise ValueError('Unverified candidate content')
        evidence=review['evidence']
        if not isinstance(evidence,list) or not 2<=len(evidence)<=20:
            raise ValueError('Review requires bounded evidence for both files')
        cited=set()
        normalized_evidence=[]
        for item in evidence:
            if (not isinstance(item,dict) or set(item)!={'path','start_line','end_line','text_sha256'}
                    or not isinstance(item['path'],str) or item['path'] not in pair
                    or type(item['start_line']) is not int or type(item['end_line']) is not int
                    or not isinstance(item['text_sha256'],str) or not re.fullmatch(r'[a-f0-9]{64}',item['text_sha256'])):
                raise ValueError('Invalid lifecycle evidence')
            path=item['path']; start=item['start_line']; end=item['end_line']
            data=lifecycle_bytes(root,path)
            if hashlib.sha256(data).hexdigest()!=entries[path]['sha256']:
                raise ValueError('Lifecycle evidence changed')
            lines=data.decode('utf-8-sig').splitlines()
            if not 1<=start<=end<=len(lines) or end-start>=100:
                raise ValueError('Lifecycle evidence range invalid')
            actual=hashlib.sha256('\n'.join(lines[start-1:end]).encode('utf-8')).hexdigest()
            if actual!=item['text_sha256']:
                raise ValueError('Lifecycle evidence text hash mismatch')
            cited.add(path)
            normalized_evidence.append(dict(item))
        if cited!=set(pair):
            raise ValueError('Lifecycle evidence must cover both candidates')
        protected=[p for p in pair if any(entries[p].get(flag) for flag in
                  ('protected','immutable','append_only','generated','historical','declared_authority'))]
        validated.append({'paths':list(pair),'proposed_classification':review['classification'],
                          'preferred_authority':preferred,'evidence':sorted(normalized_evidence,
                              key=lambda x:(x['path'],x['start_line'],x['end_line'],x['text_sha256'])),
                          'protected_or_authority_paths':protected,'state':'UNKNOWN',
                          'required_action':'HUMAN_REVIEW_REQUIRED','auto_delete':False})
    # Reject internally contradictory equivalence claims in a bounded proposal.
    # This is a consistency check, not proof that a DUPLICATE claim is true.
    parents={p:p for review in validated for p in review['paths']}
    def representative(p):
        while parents[p]!=p:
            p=parents[p]
        return p
    for review in validated:
        if review['proposed_classification']=='DUPLICATE':
            left,right=review['paths']
            parents[representative(left)]=representative(right)
    for review in validated:
        left,right=review['paths']
        if review['proposed_classification'] in ('DISTINCT','CONFLICT') and representative(left)==representative(right):
            raise ValueError('Contradictory lifecycle review classifications')
    verify_lifecycle_snapshot(root, report)
    return {'version':LIFECYCLE_REVIEW_VERSION,'snapshot_digest':report['snapshot_digest'],
            'reviews':sorted(validated,key=lambda r:r['paths']),'semantic_review_verified':False,
            'dependency_review_verified':False,'authorizes_mutation':False,'write_count':0}


def lifecycle_review_request(root, report, *, max_pairs=20):
    """Bounded offline/provider input. Source excerpts are untrusted data.

    No network or LLM call; a caller-supplied adapter may propose a review.
    The supplied excerpts are not complete semantic or dependency evidence.
    """
    root = Path(root).resolve()
    if type(max_pairs) is not int or not 1 <= max_pairs <= 100:
        raise ValueError('Review pair limit must be 1–100')
    verify_lifecycle_snapshot(root, report)
    entries = {e['path']:e for e in report['entries']}
    pairs = sorted(lifecycle_candidate_pairs(report))
    selected, skipped = [], 0
    for pair in pairs[:max_pairs]:
        excerpts = []
        for name in pair:
            entry = entries[name]
            if entry['scan_status'] != 'SCANNED' or any(entry[flag] for flag in ('protected','immutable','append_only','historical')):
                break
            # Never send a whole large document. Choose a contiguous nonblank
            # excerpt capped at 10 lines and 1200 code points per file.
            lines = lifecycle_bytes(root,name).decode('utf-8-sig').splitlines()
            first = next((i for i,line in enumerate(lines) if line.strip() and len(line)<=1200),None)
            if first is None:
                break
            end = first+1
            while end < min(len(lines),first+10) and len('\n'.join(lines[first:end+1])) <= 1200:
                end += 1
            content = '\n'.join(lines[first:end])
            excerpts.append({'path':name,'start_line':first+1,'end_line':end,
                             'text_sha256':hashlib.sha256(content.encode()).hexdigest(),
                             'text':content})
        if len(excerpts)!=2:
            skipped += 1
            continue
        selected.append({'paths':list(pair),'identical_bytes':entries[pair[0]]['sha256']==entries[pair[1]]['sha256'],
                         'declared_authorities':[name for name in pair if entries[name]['declared_authority']],
                         'excerpts':excerpts})
    verify_lifecycle_snapshot(root,report)
    return {'version':LIFECYCLE_REVIEW_VERSION,'snapshot_digest':report['snapshot_digest'],
            'pairs':selected,'candidate_pair_count':len(pairs),'omitted_pair_count':len(pairs)-len(selected),
            'unavailable_excerpt_count':skipped}


def offline_lifecycle_adapter(request):
    """Deterministic textual-only proposals; no semantic truth or permissions."""
    reviews=[]
    for pair in request['pairs']:
        exact = pair['identical_bytes']
        authorities = pair['declared_authorities']
        reviews.append({'paths':pair['paths'],'classification':'DUPLICATE' if exact else 'UNKNOWN',
                        'preferred_authority':authorities[0] if exact and len(authorities)==1 else None,
                        'evidence':[{k:v for k,v in excerpt.items() if k!='text'} for excerpt in pair['excerpts']]})
    return {'version':request['version'],'snapshot_digest':request['snapshot_digest'],'reviews':reviews}


def run_lifecycle_review_adapter(root, report, adapter=offline_lifecycle_adapter, *, max_pairs=20):
    request=lifecycle_review_request(root,report,max_pairs=max_pairs)
    # The callback receives excerpts, never credentials, a tool handle, or a
    # mutation function. This is an interface contract, not a Python sandbox.
    allowed={tuple(pair['paths']): [{k:v for k,v in excerpt.items() if k!='text'}
                                   for excerpt in pair['excerpts']] for pair in request['pairs']}
    proposal=adapter(request)
    result=lifecycle_review_plan(root,report,proposal)
    for review in result['reviews']:
        pair=tuple(review['paths'])
        if pair not in allowed or any(e not in allowed[pair] for e in review['evidence']):
            raise ValueError('Adapter review exceeds supplied evidence scope')
    result['adapter_input_pair_count']=len(allowed)
    result['omitted_pair_count']=request['omitted_pair_count']
    return result


LIFECYCLE_LINK_REPAIR_VERSION = 'dlms-link-repair/v1'
LIFECYCLE_LINK_REPAIR_FLAGS = ('declared_authority','protected','immutable','append_only','historical','generated')


def lifecycle_repair_metadata(root, source):
    """Reject metadata that a replacement cannot safely preserve."""
    target=root/source
    info=target.lstat()
    mode=stat.S_IMODE(info.st_mode)
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink!=1 or mode not in (0o600,0o644,0o755,0o700)
            or not hasattr(os,'geteuid') or info.st_uid!=os.geteuid()
            or not hasattr(os,'listxattr') or os.listxattr(target,follow_symlinks=False)):
        raise ValueError('Unsupported link repair file metadata')
    return {'mode':mode,'uid':info.st_uid,'gid':info.st_gid}


def lifecycle_link_repair_preview(root, report, source, old_target, new_target):
    """One literal, anchor-free Markdown link after a verified R100 rename.

    A dry run only. Restrict to a clean, tracked, nonprotected document and
    ordinary Markdown targets; ambiguous syntax and changed target bytes stay
    UNKNOWN. This does not authorize the existing staged rename or any write.
    """
    root=Path(root).resolve()
    verify_lifecycle_snapshot(root,report)
    entries={e['path']:e for e in report['entries']}
    names=(source,old_target,new_target)
    policy=json.loads(lifecycle_bytes(root,POLICY))
    authorities={g['document'] for g in policy['groups']}
    def ordinary(name):
        return (isinstance(name,str) and name in entries and name.endswith('.md')
                and bool(re.fullmatch(r'[A-Za-z0-9_./-]+',name)) and not Path(name).is_absolute()
                and '..' not in Path(name).parts and name==posixpath.normpath(name)
                and name not in authorities and not any(matches(name,policy.get(flag,[]))
                    for flag in LIFECYCLE_LINK_REPAIR_FLAGS if flag!='declared_authority')
                and not any(entries[name][flag] for flag in LIFECYCLE_LINK_REPAIR_FLAGS))
    if not all(ordinary(name) for name in names) or len(set(names))!=3:
        raise ValueError('Link repair requires distinct ordinary unprotected Markdown paths')
    if not entries[source]['tracked'] or entries[source]['scan_status']!='SCANNED':
        raise ValueError('Link repair source must be a scanned tracked document')
    scope=report['git_change_scope']
    if scope['unmerged'] or scope['head'] is None or any(source in item['paths'] for layer in ('staged','unstaged') for item in scope[layer]):
        raise ValueError('Link repair source must be clean in a non-conflicted Git worktree')
    if {'status':'R100','paths':[old_target,new_target]} not in scope['staged']:
        raise ValueError('Link repair requires exact staged R100 rename evidence')
    old_path=root/old_target
    if old_path.exists() or old_path.is_symlink():
        raise ValueError('Old target still exists')
    # Verify old HEAD and index bytes, plus current target bytes; the status
    # label alone is not enough when the renamed target was further edited.
    def at_root(*args):
        return git('--no-optional-locks','-C',str(root),*args)
    # Check object IDs and modes before reading a blob: no unbounded Git
    # object reads and no conversion of a symlink/submodule to a normal link.
    old_rows=at_root('ls-tree','-z','HEAD','--',old_target).split(b'\0')
    new_rows=at_root('ls-files','-s','-z','--',new_target).split(b'\0')
    if len(old_rows)!=2 or len(new_rows)!=2 or old_rows[1] or new_rows[1]:
        raise ValueError('Renamed target object is not unique')
    old_info,old_name=old_rows[0].split(b'\t',1)
    new_info,new_name=new_rows[0].split(b'\t',1)
    old_mode,kind,old_sha=old_info.decode('ascii').split()
    new_mode,new_sha,stage=new_info.decode('ascii').split()
    if (old_name.decode('utf-8')!=old_target or new_name.decode('utf-8')!=new_target
            or kind!='blob' or old_mode not in ('100644','100755') or new_mode not in ('100644','100755')
            or stage!='0' or old_sha!=new_sha):
        raise ValueError('Renamed target object is not an identical regular blob')
    current=lifecycle_bytes(root,new_target)
    if int(at_root('cat-file','-s',new_sha))!=len(current) or at_root('show',':'+new_target)!=current:
        raise ValueError('Renamed target content is not identical')
    metadata=lifecycle_repair_metadata(root,source)
    data=lifecycle_bytes(root,source)
    text=data.decode('utf-8')
    line_numbers=[number for number,target in relative_link_targets(source,text) if target==old_target]
    if len(line_numbers)!=1:
        raise ValueError('Expected one unambiguous explicit link to the old target')
    number=line_numbers[0]
    lines=text.splitlines(keepends=True)
    line=lines[number-1]
    content=line.rstrip('\r\n')
    ending=line[len(content):]
    match=re.fullmatch(r'([ ]{0,3}(?:[-*+] )?\[[^\[\]\r\n]+\]\()([A-Za-z0-9_./-]+)(\)[ \t]*)',content)
    new_relative=posixpath.relpath(new_target,posixpath.dirname(source) or '.')
    if not match or not re.fullmatch(r'[A-Za-z0-9_./-]+',new_relative):
        raise ValueError('Complex Markdown syntax requires manual review')
    updated=match.group(1)+new_relative+match.group(3)
    lines[number-1]=updated+ending
    replacement=''.join(lines).encode('utf-8')
    # Preserve every other link and every other source byte.
    before_links=list(relative_link_targets(source,text))
    expected=[(n,new_target if (n,t)==(number,old_target) else t) for n,t in before_links]
    if list(relative_link_targets(source,replacement.decode('utf-8')))!=expected:
        raise ValueError('Link repair does not preserve the expected link set')
    verify_lifecycle_snapshot(root,report)
    return {'version':LIFECYCLE_LINK_REPAIR_VERSION,'snapshot_digest':report['snapshot_digest'],
            'source':source,'old_target':old_target,'new_target':new_target,'line':number,
            'before_line':content,'after_line':updated,
            'before_sha256':hashlib.sha256(data).hexdigest(),'metadata':metadata,
            'after_sha256':hashlib.sha256(replacement).hexdigest(),
            'authorizes_mutation':False}


def lifecycle_replace_exact(root, source, expected, replacement, metadata):
    """Atomic single-file replacement under a caller's exclusive-writer lease.

    Hash checks are optimistic CAS guards, not a kernel compare-and-swap.
    Other non-cooperating writers can race between the final check and rename.
    Do not call in a shared worktree without independently established exclusion.
    """
    target=root/source
    if lifecycle_bytes(root,source)!=expected:
        raise ValueError('Link repair CAS mismatch')
    if lifecycle_repair_metadata(root,source)!=metadata:
        raise ValueError('Link repair metadata changed')
    mode=metadata['mode']
    temp=None
    try:
        with tempfile.NamedTemporaryFile(dir=target.parent,prefix='.shelter-dlms-repair-',delete=False) as stream:
            temp=Path(stream.name)
            stream.write(replacement)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temp,mode)
        if lifecycle_repair_metadata(root,temp.relative_to(root))!=metadata or lifecycle_repair_metadata(root,source)!=metadata:
            raise ValueError('Link repair metadata mismatch before replacement')
        if lifecycle_bytes(root,source)!=expected:
            raise ValueError('Link repair CAS mismatch before replacement')
        os.replace(temp,target)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def verify_lifecycle_repairs_after(root, report, plans):
    expected=dict(report['snapshot_fingerprints'])
    for plan in plans:
        source=plan['source']
        if lifecycle_repair_metadata(root,source)!=plan['metadata']:
            raise ValueError('Link repair metadata changed')
        expected[source]=plan['after_sha256']
        if (plan['line'],plan['new_target']) not in list(relative_link_targets(source,lifecycle_bytes(root,source).decode('utf-8'))):
            raise ValueError('Link repair postcondition target missing')
    if any(lifecycle_file_digest(root,p)!=digest for p,digest in expected.items()):
        raise ValueError('Link repair postcondition content changed')
    previous=report['git_change_scope']
    after=lifecycle_git_scope(root)
    expected_scope={**previous,'unstaged':sorted([*previous['unstaged'],*({'status':'M','paths':[p['source']]} for p in plans)],
                                                 key=lambda row:row['paths'])}
    after['unstaged']=sorted(after['unstaged'],key=lambda row:row['paths'])
    if after!=expected_scope:
        raise ValueError('Link repair postcondition Git scope changed')


def verify_lifecycle_repair_after(root, report, plan):
    return verify_lifecycle_repairs_after(root,report,[plan])


def apply_lifecycle_link_repair(root, report, plan, *, approved_plan_digest, exclusive_writer=False):
    """Legacy single-file repair participates in the batch writer lock."""
    root=Path(root).resolve()
    if not isinstance(plan,dict) or approved_plan_digest!=graphify.fingerprint(plan):
        raise ValueError('Link repair requires exact external approval and exclusive writer')
    with _batch_lock(root,exclusive_writer) as directory:
        if _batch_load(directory) is not None:
            raise RuntimeError('Pending transaction; recover before applying')
        return _apply_lifecycle_link_repair(root,report,plan,approved_plan_digest=approved_plan_digest,exclusive_writer=exclusive_writer)


def _apply_lifecycle_link_repair(root, report, plan, *, approved_plan_digest, exclusive_writer=False):
    """Explicitly approved, *single-file* low-risk link repair primitive.

    No CLI/agent auto-apply, no deletion, no authority/protected writes, no
    generic text patching. Approval comes from a trusted caller, not the plan.
    The caller must establish exclusive access independently. No crash-durable
    journal or multi-file transaction is claimed; verify/rollback are local.
    """
    root=Path(root).resolve()
    if exclusive_writer is not True or not isinstance(plan,dict) or approved_plan_digest!=graphify.fingerprint(plan):
        raise ValueError('Link repair requires exact external approval and exclusive writer')
    if (plan.get('version')!=LIFECYCLE_LINK_REPAIR_VERSION or plan.get('snapshot_digest')!=report.get('snapshot_digest')
            or 'lexical_cache' in report or plan.get('authorizes_mutation') is not False):
        raise ValueError('Invalid link repair plan')
    source=plan['source']
    before=lifecycle_bytes(root,source)
    if hashlib.sha256(before).hexdigest()==plan['after_sha256']:
        # Retry makes no write and cannot claim who produced these bytes.
        verify_lifecycle_repair_after(root,report,plan)
        return {'status':'ALREADY_IN_EXPECTED_STATE','write_count':0,'source':source}
    actual=lifecycle_link_repair_preview(root,report,source,plan['old_target'],plan['new_target'])
    if actual!=plan:
        raise ValueError('Stale or modified link repair plan')
    lines=before.decode('utf-8').splitlines(keepends=True)
    line=lines[plan['line']-1]
    lines[plan['line']-1]=plan['after_line']+line[len(plan['before_line']):]
    replacement=''.join(lines).encode('utf-8')
    if hashlib.sha256(replacement).hexdigest()!=plan['after_sha256']:
        raise ValueError('Link repair replacement mismatch')
    verify_lifecycle_snapshot(root,report)
    lifecycle_replace_exact(root,source,before,replacement,plan['metadata'])
    try:
        verify_lifecycle_repair_after(root,report,plan)
    except Exception as exc:
        # Do not restore over another writer's bytes. Only undo our exact
        # replacement; retain concurrent changes and surface rollback conflict.
        try:
            lifecycle_replace_exact(root,source,replacement,before,plan['metadata'])
        except (OSError,ValueError) as rollback_exc:
            raise RuntimeError('Link repair rollback conflict; concurrent content preserved') from rollback_exc
        raise ValueError('Link repair verification failed; original bytes restored') from exc
    return {'status':'APPLIED','write_count':1,'source':source}


# One private journal per ordinary Git working tree. All cooperating writers
# must use the same lock; an external exclusive lease is still mandatory.
# This protocol gives recoverable all-or-nothing outcomes, NOT instantaneous
# multi-file visibility to arbitrary worktree readers.
LIFECYCLE_BATCH_VERSION = 'dlms-link-batch/v1'
LIFECYCLE_BATCH_LIMIT = 16


def lifecycle_batch_plan(plans):
    if not isinstance(plans,list) or not 1 <= len(plans) <= LIFECYCLE_BATCH_LIMIT:
        raise ValueError('Invalid batch size')
    if any(not isinstance(p,dict) or p.get('version')!=LIFECYCLE_LINK_REPAIR_VERSION
           or any(not isinstance(p.get(k),str) for k in ('source','old_target','new_target')) for p in plans):
        raise ValueError('Invalid batch member')
    sources={p['source'] for p in plans}
    if len(sources)!=len(plans) or any(p.get(k) in sources for p in plans for k in ('old_target','new_target')):
        raise ValueError('Overlapping batch sources or targets')
    return {'version':LIFECYCLE_BATCH_VERSION,'plans':sorted(plans,key=lambda p:p['source'])}


def _batch_fsync_dir(path):
    fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _batch_private(path, directory=False):
    s=path.lstat()
    if ((not stat.S_ISDIR(s.st_mode) if directory else not stat.S_ISREG(s.st_mode))
            or s.st_uid!=os.geteuid() or stat.S_IMODE(s.st_mode)!=(0o700 if directory else 0o600)
            or (not directory and s.st_nlink!=1)):
        raise ValueError('Unsafe transaction journal or lock')


@contextmanager
def _batch_lock(root, exclusive_writer):
    if exclusive_writer is not True or os.name!='posix':
        raise ValueError('Batch requires independently established exclusive POSIX access')
    import fcntl
    gitdir=root/'.git'
    if gitdir.is_symlink() or not gitdir.is_dir() or gitdir.resolve()!=gitdir:
        raise ValueError('Batch requires ordinary Git working tree')
    actual=git('-C',str(root),'rev-parse','--absolute-git-dir').decode().strip()
    if Path(actual)!=gitdir:
        raise ValueError('Unexpected Git directory')
    directory=gitdir/'shelter-dlms-transaction'
    directory.mkdir(mode=0o700,exist_ok=True)
    _batch_private(directory,True)
    _batch_fsync_dir(gitdir)
    fd=os.open(directory/'lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    try:
        _batch_private(directory/'lock')
        if not os.path.samestat(os.fstat(fd),(directory/'lock').lstat()):
            raise ValueError('Transaction lock identity changed')
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        _batch_fsync_dir(directory)
        yield directory
    finally:
        os.close(fd)


def _batch_store(directory, body):
    payload={'body':body,'sha256':graphify.fingerprint(body)}
    # The same private directory is used for all temporary files so that a
    # process crash never leaves untracked or partially-written Markdown.
    temp=directory/'journal.next'
    if temp.exists() or temp.is_symlink():
        _batch_private(temp)
        temp.unlink()
    fd=os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'w',encoding='utf-8') as stream:
        json.dump(payload,stream,sort_keys=True,separators=(',',':'))
        stream.flush();os.fsync(stream.fileno())
    os.replace(temp,directory/'journal.json')
    _batch_fsync_dir(directory)


def _batch_load(directory):
    path=directory/'journal.json'
    if not path.exists() and not path.is_symlink():
        return None
    _batch_private(path)
    # Each before/after blob is at most 2 MiB, base64 encoded; limit metadata too.
    if path.stat().st_size>100*1024*1024:
        raise ValueError('Transaction journal exceeds size limit')
    payload=json.loads(path.read_text(encoding='utf-8'))
    body=payload['body']
    if (payload['sha256']!=graphify.fingerprint(body) or body['version']!=LIFECYCLE_BATCH_VERSION
            or body['state'] not in ('PREPARED','COMMITTED') or not 1<=len(body['rows'])<=LIFECYCLE_BATCH_LIMIT):
        raise ValueError('Corrupt transaction journal; manual review required')
    return body


def _batch_identity(root):
    s=root.stat()
    scope=lifecycle_git_scope(root)
    return {'root':str(root),'device':s.st_dev,'inode':s.st_ino,'head':scope['head'],
            'index_digest':scope['index_digest'],'policy':lifecycle_file_digest(root,POLICY)}


def _batch_decode(root,directory,body):
    if body['identity']!=_batch_identity(root):
        raise ValueError('Transaction identity or policy changed; retain journal')
    batch=body['batch']
    if (batch!=lifecycle_batch_plan(batch['plans'])
            or graphify.fingerprint(batch)!=body['approval_digest']
            or len(batch['plans'])!=len(body['rows'])):
        raise ValueError('Transaction journal approval mismatch')
    rows=[];seen=set()
    for row,plan in zip(body['rows'],batch['plans']):
        if any(row[k]!=plan[k] for k in ('source','metadata','before_sha256','after_sha256')):
            raise ValueError('Transaction journal row differs from approved plan')
        source=row['source']
        if (not isinstance(source,str) or not re.fullmatch(r'[A-Za-z0-9_./-]+',source)
                or not source.endswith('.md') or source in seen or source!=posixpath.normpath(source)
                or Path(source).is_absolute() or '..' in Path(source).parts or '.git' in Path(source).parts):
            raise ValueError('Invalid transaction path')
        seen.add(source)
        before=base64.b64decode(row['before'],validate=True);after=base64.b64decode(row['after'],validate=True)
        if (before==after or max(len(before),len(after))>LIFECYCLE_MAX_BYTES
                or hashlib.sha256(before).hexdigest()!=row['before_sha256']
                or hashlib.sha256(after).hexdigest()!=row['after_sha256']):
            raise ValueError('Invalid transaction bytes')
        current=lifecycle_bytes(root,source)
        if (current not in (before,after) or lifecycle_repair_metadata(root,source)!=row['metadata']
                or (root/source).parent.stat().st_dev!=directory.stat().st_dev):
            raise RuntimeError('Transaction conflict; concurrent content preserved; journal retained')
        rows.append((row,before,after,current))
    return rows


def _batch_replace(root,directory,row,expected,replacement):
    source=row['source'];target=root/source
    if lifecycle_bytes(root,source)!=expected or lifecycle_repair_metadata(root,source)!=row['metadata']:
        raise RuntimeError('Transaction CAS mismatch; concurrent content preserved')
    temp=directory/'replacement.next'
    if temp.exists() or temp.is_symlink():
        # A previous crash may leave our private, not-yet-published temp.
        s=temp.lstat()
        if not stat.S_ISREG(s.st_mode) or s.st_uid!=os.geteuid() or s.st_nlink!=1:
            raise ValueError('Unsafe replacement temporary file')
        temp.unlink()
    fd=os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'wb') as stream:
        stream.write(replacement);stream.flush()
        os.fchmod(stream.fileno(),row['metadata']['mode']);os.fsync(stream.fileno())
    if (lifecycle_repair_metadata(root,temp.relative_to(root))!=row['metadata']
            or lifecycle_bytes(root,source)!=expected or lifecycle_repair_metadata(root,source)!=row['metadata']):
        raise RuntimeError('Transaction CAS/metadata mismatch; journal retained')
    os.replace(temp,target)
    _batch_fsync_dir(target.parent);_batch_fsync_dir(directory)


def _batch_finish(directory):
    # Remove only our verified journal after recovery/commit. The lock file
    # remains permanently so independent processes cannot lock different inodes.
    for name in ('replacement.next','journal.next'):
        path=directory/name
        if path.exists() or path.is_symlink():
            s=path.lstat()
            if not stat.S_ISREG(s.st_mode) or s.st_uid!=os.geteuid() or s.st_nlink!=1:
                raise ValueError('Unsafe transaction temporary file')
            path.unlink()
    (directory/'journal.json').unlink()
    _batch_fsync_dir(directory)


def _batch_recover(root,directory,body):
    # Validate every source before restoring any; unknown edits fail closed.
    rows=_batch_decode(root,directory,body)
    if body['state']=='COMMITTED':
        if any(current!=after for _,_,after,current in rows):
            raise RuntimeError('Committed transaction conflict; journal retained')
        status='COMMITTED'
    else:
        for row,before,after,current in reversed(rows):
            if current==after:
                _batch_replace(root,directory,row,after,before)
        if any(current!=before for _,before,_,current in _batch_decode(root,directory,body)):
            raise RuntimeError('Rollback incomplete; journal retained')
        status='ROLLED_BACK'
    _batch_finish(directory)
    return {'status':status,'approval_digest':body['approval_digest']}


def recover_lifecycle_link_batch(root, *, approved_plan_digest, exclusive_writer=False):
    """Explicit recovery. A PREPARED journal rolls back; COMMITTED is retained.

    No new authorization is inferred from the journal. Recovery never overwrites
    bytes other than the precise previously authorized before/after values.
    """
    root=Path(root).resolve()
    with _batch_lock(root,exclusive_writer) as directory:
        body=_batch_load(directory)
        if body is None:
            return {'status':'NO_PENDING_TRANSACTION'}
        if body['approval_digest']!=approved_plan_digest:
            raise ValueError('Recovery requires original external approval')
        return _batch_recover(root,directory,body)


def apply_lifecycle_link_batch(root,report,plans,*,approved_plan_digest,exclusive_writer=False):
    """Durable, bounded batch of the existing verified literal link repairs.

    Not a generic patch tool. No CLI/agent automatic writer. All readers/writers
    needing isolation must honor the external exclusive lease; ordinary readers
    can observe intermediate filesystem states. Git index is never modified.
    """
    root=Path(root).resolve();batch=lifecycle_batch_plan(plans)
    if approved_plan_digest!=graphify.fingerprint(batch):
        raise ValueError('Batch requires exact external approval')
    with _batch_lock(root,exclusive_writer) as directory:
        if _batch_load(directory) is not None:
            raise RuntimeError('Pending transaction; recover before applying')
        plans=batch['plans']
        if any(p.get('snapshot_digest')!=report.get('snapshot_digest') or p.get('authorizes_mutation') is not False for p in plans) or 'lexical_cache' in report:
            raise ValueError('Invalid batch snapshot')
        if all(lifecycle_file_digest(root,p['source'])==p['after_sha256'] for p in plans):
            verify_lifecycle_repairs_after(root,report,plans)
            return {'status':'ALREADY_IN_EXPECTED_STATE','write_count':0}
        rows=[]
        for p in plans:
            if lifecycle_link_repair_preview(root,report,p['source'],p['old_target'],p['new_target'])!=p:
                raise ValueError('Stale or modified batch member')
            before=lifecycle_bytes(root,p['source'])
            lines=before.decode('utf-8').splitlines(keepends=True);i=p['line']-1
            lines[i]=p['after_line']+lines[i][len(p['before_line']):]
            after=''.join(lines).encode('utf-8')
            if hashlib.sha256(after).hexdigest()!=p['after_sha256'] or len(after)>LIFECYCLE_MAX_BYTES:
                raise ValueError('Invalid batch replacement')
            rows.append({**{k:p[k] for k in ('source','metadata','before_sha256','after_sha256')},
                         'before':base64.b64encode(before).decode('ascii'),'after':base64.b64encode(after).decode('ascii')})
        verify_lifecycle_snapshot(root,report)
        body={'version':LIFECYCLE_BATCH_VERSION,'state':'PREPARED','approval_digest':approved_plan_digest,
              'identity':_batch_identity(root),'batch':batch,'rows':rows}
        _batch_decode(root,directory,body)
        _batch_store(directory,body)  # WAL durable before any target write
        try:
            for row,before,after,current in _batch_decode(root,directory,body):
                if current!=before:
                    raise RuntimeError('Unexpected pre-apply state')
                _batch_replace(root,directory,row,before,after)
            verify_lifecycle_repairs_after(root,report,plans)
        except Exception:
            _batch_recover(root,directory,body)
            raise
        # If writing the commit marker itself fails, leave the journal for
        # explicit recovery, rather than guessing which marker reached disk.
        body['state']='COMMITTED';_batch_store(directory,body)
        _batch_finish(directory)
        return {'status':'APPLIED','write_count':len(rows)}


def source_rows(rows, patterns):
    return {p: v[2] for p, v in rows.items() if matches(p, patterns)}


def digest(rows):
    return graphify.fingerprint(rows)


def changes(before, after):
    return sorted(p for p in before.keys() | after.keys() if before.get(p) != after.get(p))


def relative_link_targets(path, content):
    """Existing bounded Markdown relative-file parser; no anchor claims."""
    fenced = False
    for number, line in enumerate(content.splitlines(), 1):
        if re.match(r"^\s*(?:\x60{3,}|~{3,})", line):
            fenced = not fenced
            continue
        if fenced:
            continue
        for match in re.finditer(r"\]\(([^()\s]+)\)", line):
            target = unquote(match.group(1).split("#", 1)[0])
            if not target or target.startswith(("/", "//")) or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                continue
            yield number, posixpath.normpath(posixpath.join(posixpath.dirname(path), target))


def local_links(path, content, rows):
    """Only explicit Markdown relative file links, not examples in fenced code.
    Anchors, external URLs and inline prose are intentionally not certified.
    """
    return [{"path": path, "line": number, "target": resolved}
            for number, resolved in relative_link_targets(path,content)
            if resolved not in rows and not any(p.startswith(resolved + "/") for p in rows)]


def protected_errors(before, after, policy):
    errors = []
    for path in changes(before, after):
        if path in before and matches(path, policy["immutable"]):
            errors.append("protected evidence modified/deleted: " + path)
        elif path in before and path not in after and matches(path, policy["protected"]):
            errors.append("protected file deleted: " + path)
    return errors


def append_only_errors(snapshots):
    """Check every recorded version, not only the original frozen prefix."""
    errors = []
    for (old_rev, old), (new_rev, new) in zip(snapshots, snapshots[1:]):
        if new is None or old is None or not new.startswith(old):
            errors.append("append-only evidence rewritten: " + old_rev + " -> " + new_rev)
    return errors


def check_append_history(path, revision, bootstrap):
    try:
        subprocess.run(["git", "merge-base", "--is-ancestor", bootstrap, revision],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        return ["append-only baseline not an ancestor: " + path]
    revisions = [bootstrap] + git("rev-list", "--first-parent", "--reverse",
                                 bootstrap + ".." + revision, "--", path).decode().splitlines()
    snapshots = []
    for rev in revisions:
        try:
            content = git("show", rev + ":" + path)
        except subprocess.CalledProcessError:
            content = None
        snapshots.append((rev, content))
    return [path + ": " + error for error in append_only_errors(snapshots)]


def evaluate(revision, base, policy, receipts, rows, baseline, comparison):
    """Evaluate metadata and only the managed documents, not the entire source."""
    errors, pending, groups = [], [], []
    changed = changes(comparison, rows)
    all_dependencies = set()
    for group in policy["groups"]:
        name, doc, patterns = group["id"], group["document"], group["sources"]
        current = source_rows(rows, patterns)
        initial = source_rows(baseline, patterns)
        all_dependencies.update(current)
        all_dependencies.update(initial)
        if not current or doc not in rows:
            errors.append("missing authority/dependency: " + name)
            continue
        for authority in group["authorities"]:
            if authority not in rows:
                errors.append("missing authority: " + authority)
        for test in group.get("tests", []):
            if test not in rows:
                errors.append("missing test: " + test)
        fp = digest(current)
        document_sha = rows[doc][2]
        receipt = receipts.get(name, {})
        bound = (receipt.get("source_fingerprint") == fp
                 and receipt.get("document_blob") == document_sha
                 and bool(receipt.get("reason", "").strip()))
        verified = bound and receipt.get("status", "reviewed") == "reviewed"
        acknowledged = bound and receipt.get("status") == "pending"
        impacted = sorted(set(changed) & (set(current) | set(initial)))
        state = "CURRENT" if verified else ("STALE" if current != initial or receipt else "UNKNOWN")
        if not verified:
            pending.append({"id": name, "document": doc, "state": state,
                            "changed_sources": changes(initial, current),
                            "source_fingerprint": fp, "document_blob": document_sha,
                            "acknowledged_pending": acknowledged,
                            "required": "review content, then explicitly record source fingerprint and document blob"})
        if state == "STALE" and group.get("critical", True) and not acknowledged:
            errors.append("critical document requires review: " + name)
        groups.append({"id": name, "document": doc, "state": state,
                       "authorities": group["authorities"], "dependencies": sorted(current),
                       "tests": group.get("tests", []), "source_fingerprint": fp,
                       "document_blob": document_sha, "impacted_by_diff": impacted,
                       "review": receipt if verified or acknowledged else None})
    for before in (baseline, comparison):
        for error in protected_errors(before, rows, policy):
            if error not in errors:
                errors.append(error)
    unknown_receipts = sorted(set(receipts) - {g["id"] for g in policy["groups"]})
    errors.extend("unknown review id: " + key for key in unknown_receipts)
    by_doc = {g["document"]: g for g in groups}
    entries = []
    for path, info in sorted(rows.items()):
        generated = matches(path, policy["generated"])
        historical = matches(path, policy["historical"])
        protected = matches(path, policy["protected"] + policy["immutable"])
        group = by_doc.get(path)
        linked = [g for g in groups if path in g["dependencies"]]
        state = group["state"] if group else ("ARCHIVED" if historical else "UNKNOWN")
        entries.append({"path": path, "blob": info[2], "state": state,
                        "generation": "GENERATED" if generated else "MANUAL",
                        "protection": "PROTECTED" if protected else "REVIEW_REQUIRED",
                        "module": path.split("/")[0] if "/" in path else "project",
                        "purpose": "managed documentation" if group else
                        ("declared source authority/dependency" if linked else "unclassified"),
                        "dependencies": group["dependencies"] if group else [],
                        "authorities": group["authorities"] if group else [],
                        "affected_documents": sorted(g["document"] for g in linked),
                        "tests": sorted(set(t for g in linked + ([group] if group else []) for t in g["tests"])),
                        "source_fingerprint": group["source_fingerprint"] if group else None,
                        "last_verified": group["review"] if group else None,
                        "auto_update": generated, "auto_delete": False,
                        "replacement": None})
    # Exact duplicate candidates only; never delete or assume unreferenced means dead.
    duplicates = {}
    for entry in entries:
        if entry["path"].endswith(".md") and entry["generation"] == "MANUAL":
            duplicates.setdefault(entry["blob"], []).append(entry["path"])
    return {"revision": revision, "base": base, "changed": changed,
            "groups": groups, "pending": pending, "errors": errors, "files": entries,
            "duplicate_candidates": duplicate_groups(duplicates),
            "unmapped_changed_source": [p for p in changed if graphify.eligible(p) and p not in all_dependencies]}


def graph_impacts(index, changed, groups, max_nodes=60, depth=2):
    """Use existing bounded module leads, never re-extract or emit the graph."""
    seeds = sorted(p for p in changed if graphify.eligible(p))
    frontier = seeds[:max_nodes]
    visited = set(frontier)
    missing, edges = [], []
    truncated = len(seeds) > max_nodes
    for _ in range(depth):
        nxt = []
        for path in frontier:
            key = hashlib.sha256(path.encode()).hexdigest()[:16] + ".md"
            page = index / "modules" / key
            if not page.is_file():
                missing.append(path)
                continue
            for direction, other, relation in re.findall(
                    r"^- (in|out): \x60([^\x60]+)\x60 \(([^)]+)\)$", page.read_text(encoding="utf-8"), re.M):
                if len(edges) >= 120:
                    truncated = True
                    break
                edges.append({"path": path, "other": other, "direction": direction, "relation": relation})
                if other not in visited:
                    if len(visited) >= max_nodes:
                        truncated = True
                        continue
                    visited.add(other)
                    nxt.append(other)
        frontier = sorted(nxt)
    impacted = []
    for group in groups:
        overlap = sorted(visited.intersection(group["dependencies"]) - set(seeds))
        if overlap:
            impacted.append({"id": group["id"], "document": group["document"], "via": overlap,
                             "classification": "possible_stale", "requires_content_review": True})
    return {"seed_count": len(seeds), "visited": sorted(visited), "edges": edges,
            "missing_module_pages": sorted(set(missing)), "truncated": truncated,
            "possible_impacts": impacted, "coverage": "bounded static leads, not proof of absence"}


def check_reference(reference, content):
    """Check explicitly registered Python definitions and optional line anchors."""
    syntax = ast.parse(content)
    if "endpoint" in reference:
        method = reference["method"].lower()
        path = reference["endpoint"]
        for node in ast.walk(syntax):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for decorator in node.decorator_list:
                if (isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Attribute)
                        and decorator.func.attr == method and decorator.args
                        and isinstance(decorator.args[0], ast.Constant)
                        and decorator.args[0].value == path):
                    return None
        return "registered literal endpoint not found: " + method.upper() + " " + path
    if "symbol" not in reference:
        return None
    symbol = reference["symbol"]
    nodes = [n for n in ast.walk(syntax) if isinstance(
        n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == symbol]
    if not nodes:
        return "symbol not found: " + symbol
    if "line" in reference and all(n.lineno != reference["line"] for n in nodes):
        return "line moved: " + symbol
    return None


def active_state(content, expected_branch=None, expected_pr=None):
    """Only the top current block is authoritative; do not inspect historical prose."""
    active = content.split("\n---\n", 1)[0]
    pairs = re.findall(r"^- (Active branch|Active PR|Active phase|N2 gate|N3 state|NF state): ([^\n]+)$", active, re.M)
    state = dict(pairs)
    errors = ["duplicate active checkpoint field: " + key for key in sorted(state)
              if sum(name == key for name, _ in pairs) > 1]
    for key in ("Active branch", "Active PR", "Active phase", "N2 gate", "N3 state", "NF state"):
        if key not in state:
            errors.append("missing active checkpoint field: " + key)
    if expected_branch and state.get("Active branch") != expected_branch:
        errors.append("active branch mismatch")
    if expected_pr and state.get("Active PR") != str(expected_pr):
        errors.append("active PR mismatch")
    if state.get("Active phase") not in ("N1", "N2", "N3", "NF"):
        errors.append("invalid active phase")
    if state.get("N2 gate") not in ("IN_PROGRESS", "VERIFIED", "BLOCKED"):
        errors.append("invalid N2 gate")
    authorized_parallel = ("- N3 early-start authorization: USER_2026-11-29" in active.splitlines()
                           and state.get("Active phase") == "N3"
                           and state.get("N3 state") == "IN_PROGRESS"
                           and state.get("NF state") == "NOT_STARTED")
    if state.get("N2 gate") != "VERIFIED" and not authorized_parallel and (
            state.get("N3 state") != "NOT_STARTED" or state.get("NF state") != "NOT_STARTED"
            or state.get("Active phase") in ("N3", "NF")):
        errors.append("N3/NF cannot start before N2 verification")
    return state, errors


def operational_errors(report):
    """Operational CI enforces structural integrity, not human review receipts.

    Preserve the full legacy findings and pending states for research. Only an
    exact known pending-document review finding is advisory in this mode.
    """
    advisory = {"critical document requires review: " + group["id"]
                for group in report["pending"] if group["state"] == "STALE"}
    return [error for error in report["errors"] if error not in advisory]


def final_errors(report):
    errors = []
    if report.get("active_state") and report["active_state"].get("N2 gate") != "VERIFIED":
        errors.append("final acceptance requires N2 verification; early N3 start is not acceptance")
    if report.get("active_state") and report["active_state"].get("N3 state") != "VERIFIED":
        errors.append("final acceptance requires N3 verification")
    if report["graphify"]["status"] != "fresh":
        errors.append("final acceptance requires fresh Graphify")
    if report["pending"]:
        errors.append("final acceptance requires all managed documents reviewed")
    impacts = report.get("graph_impact", {})
    if (report["unmapped_changed_source"] or impacts.get("truncated")
            or impacts.get("missing_module_pages") or impacts.get("possible_impacts")) and not report.get("coverage_reviewed"):
        errors.append("final acceptance requires changed-source and Graphify impact coverage review")
    if any(not item.get("reviewed") for item in report.get("protected_review", [])):
        errors.append("final acceptance requires protected change review")
    return errors


def audit(revision, base, index=None, allow_prior_index=False, expected_branch=None, expected_pr=None):
    revision = git("rev-parse", revision + "^{commit}").decode().strip()
    base = git("rev-parse", base + "^{commit}").decode().strip()
    rows = tree(revision)
    policy = json.loads(blob(revision, POLICY, rows))
    reviews = json.loads(blob(revision, RECEIPTS, rows))
    receipts = reviews.get("documents", {})
    baseline = tree(policy["bootstrap_source"])
    comparison = tree(base)
    report = evaluate(revision, base, policy, receipts, rows, baseline, comparison)
    report["active_state"], state_errors = active_state(blob(revision, "CHECKPOINT.md", rows), expected_branch, expected_pr)
    report["errors"].extend(state_errors)
    report["protected_review"] = []
    for path in sorted(p for p in baseline if matches(p, policy.get("append_only", []))):
        report["errors"].extend(check_append_history(path, revision, policy["bootstrap_source"]))
        if path in comparison:
            if path not in rows or not git("show", revision + ":" + path).startswith(git("show", base + ":" + path)):
                report["errors"].append("append-only evidence differs from PR base prefix: " + path)
    report["unreviewed_deletions"] = []
    for path in sorted(set(comparison) - set(rows)):
        if matches(path, policy["generated"]):
            continue
        receipt = reviews.get("deletions", {}).get(path, {})
        replacement = receipt.get("replacement")
        if (receipt.get("old_blob") != comparison[path][2] or not receipt.get("reason", "").strip()
                or (replacement is not None and replacement not in rows)):
            report["unreviewed_deletions"].append(path)
    if report["unreviewed_deletions"]:
        report["errors"].append("non-generated deletion requires explicit safety review")
    for path in changes(baseline, rows):
        if path not in baseline:
            continue
        if matches(path, policy.get("append_only", [])):
            continue
        elif path in rows and matches(path, policy["protected"]) and not matches(path, policy["immutable"]):
            report["protected_review"].append({"path": path, "old_blob": baseline[path][2],
                                                "new_blob": rows[path][2], "requires_review": True})
    report["invalid_links"] = []
    for group in report["groups"]:
        issues = local_links(group["document"], blob(revision, group["document"], rows), rows)
        report["invalid_links"].extend(issues)
    if report["invalid_links"]:
        report["errors"].append("managed documentation contains broken relative file links")
    report["invalid_references"] = []
    for group in policy["groups"]:
        for reference in group.get("references", []):
            path = reference["path"]
            try:
                issue = check_reference(reference, blob(revision, path, rows))
            except (ValueError, SyntaxError, UnicodeError) as exc:
                issue = str(exc)
            if issue:
                report["invalid_references"].append({"group": group["id"], "reference": reference, "issue": issue})
    if report["invalid_references"]:
        report["errors"].append("registered source reference invalid")
    if index is not None:
        report["graphify"] = graphify.verify(index, revision, check_worktree=False, check_graph=True)
        status = report["graphify"]["status"]
        usable = status == "fresh"
        if status == "stale" and allow_prior_index:
            prior = graphify.verify(index, report["graphify"]["source_sha"], check_worktree=False, check_graph=True)
            if prior["status"] == "fresh":
                report["graphify"]["status"] = "prior_graph_only"
                usable = True
        if not usable:
            report["errors"].append("Graphify index not fresh or verified prior snapshot")
        else:
            report["graph_impact"] = graph_impacts(index, report["changed"], report["groups"])
            if status == "fresh":
                for entry in report["files"]:
                    if entry["generation"] == "GENERATED" and entry["path"].startswith("graphify-out/"):
                        entry["state"] = "CURRENT"
    else:
        report["graphify"] = {"status": "not_checked"}
    # Explicit coverage/protection/lifecycle attestations are bound to the exact
    # relevant contents. No receipt is created automatically by running audit.
    coverage = {"unmapped": {p: rows.get(p, comparison.get(p))[2] for p in report["unmapped_changed_source"]},
                "graph_source": report["graphify"].get("source_fingerprint"),
                "impact": report.get("graph_impact", {})}
    report["coverage_fingerprint"] = digest(coverage)
    receipt = reviews.get("coverage", {})
    report["coverage_reviewed"] = (receipt.get("fingerprint") == report["coverage_fingerprint"]
                                   and bool(receipt.get("reason", "").strip()))
    for item in report["protected_review"]:
        receipt = reviews.get("protected", {}).get(item["path"], {})
        item["reviewed"] = (receipt.get("old_blob") == item["old_blob"]
                            and receipt.get("new_blob") == item["new_blob"]
                            and bool(receipt.get("reason", "").strip()))
    entries = {entry["path"]: entry for entry in report["files"]}
    for path, receipt in reviews.get("lifecycle", {}).items():
        entry = entries.get(path)
        state = receipt.get("state")
        replacement = receipt.get("replacement")
        if (entry is None or receipt.get("blob") != entry["blob"]
                or state not in ("REDUNDANT", "DEPRECATED", "ARCHIVED")
                or not receipt.get("reason", "").strip()
                or (replacement is not None and (replacement == path or replacement not in entries))
                or entry["protection"] == "PROTECTED"):
            report["errors"].append("invalid lifecycle review: " + path)
        else:
            entry["state"] = state
            entry["replacement"] = replacement
            entry["lifecycle_review"] = receipt
    if "governance_shadow" in policy:
        verified = governance.graph_integrity(index, revision, report["graphify"]["status"])
        try:
            report["governance"] = governance.report_for(
                report, policy, rows, comparison,
                lambda rev, path: blob(rev, path, rows if rev == revision else comparison),
                graph_verified=verified)
        except (KeyError, ValueError, TypeError) as exc:
            report["errors"].append("DEPENDENCY_MAPPING_INVALID: " + str(exc))
        if report["graphify"]["status"] == "fresh" and not verified:
            report["errors"].append("GRAPH_INDEX_STALE: derived pages or pinned extractor do not match")
    return report


def render_summary(report):
    lines = ["# Document impact report", "", "Revision: " + report["revision"],
             "Graphify: " + report["graphify"]["status"], ""]
    lines.append("## Pending managed documentation")
    for item in report["pending"]:
        lines.append("- " + item["id"] + ": " + item["state"] + " — " + item["document"])
        for path in item["changed_sources"]:
            lines.append("  - changed: " + path)
    lines.extend(["", "## Review and consistency", "- Coverage fingerprint: " + report["coverage_fingerprint"],
                  "- Coverage reviewed: " + str(report["coverage_reviewed"]),
                  "- Unmapped changed sources: " + str(len(report["unmapped_changed_source"])),
                  "- Exact duplicate candidates: " + str(len(report["duplicate_candidates"])),
                  "- Confirmed reference/link errors: " + str(len(report["invalid_references"]) + len(report["invalid_links"])),
                  "- Gate errors: " + str(len(report["errors"]))])
    lines.extend("- " + error for error in report["errors"])
    for group in report.get("governance", {}).get("groups", []):
        lines.append("- " + group["group"] + " " + group["impact"] + " " + ", ".join(group["reason_codes"]))
    plan = report.get("governance", {}).get("operational_shadow")
    if plan:
        lines.extend(["", "## Owner operational shadow — not authorization",
                      "- Policy migration required: " + str(plan["policy_migration_required"]),
                      "- Non-review errors: " + str(len(plan["nonreview_errors"])),
                      "- Coverage review required: " + str(plan["coverage_review_required"])])
        lines.extend("- " + item["group"] + ": " + item["route"] for item in plan["requirements"])
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", default="HEAD")
    parser.add_argument("--base")
    parser.add_argument("--index", type=Path)
    parser.add_argument("--allow-prior-index", action="store_true", help="use verified prior snapshot for impact leads, not freshness acceptance")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--summary", type=Path)
    parser.add_argument("--check", action="store_true", help="legacy receipt-enforcing document audit")
    parser.add_argument("--operational-check", action="store_true", help="automatic integrity audit; pending human review remains advisory")
    parser.add_argument("--tracked-ignored-base", help="read-only gate against newly tracked .gitignore paths relative to an existing commit")
    parser.add_argument("--lifecycle-scan", action="store_true", help="read-only Markdown worktree duplicate candidates; no acceptance or deletion")
    parser.add_argument("--lifecycle-maintenance", action="store_true", help="compact read-only lifecycle advisory summary")
    parser.add_argument("--lifecycle-changed", action="store_true", help="limit candidate comparisons to Git change/declared impact leads; still reads all Markdown")
    parser.add_argument("--lifecycle-cache-dir", type=Path, help="optional private external directory for disposable advisory lexical cache")
    parser.add_argument("--lifecycle-link-repair", nargs=3, metavar=("SOURCE","OLD","NEW"), help="dry-run one verified ordinary Markdown link repair")
    parser.add_argument("--lifecycle-offline-review", action="store_true", help="bounded deterministic textual review proposals, no LLM or writes")
    parser.add_argument("--lifecycle-review-plan", type=Path, help="validate an untrusted structured review against a fresh read-only lifecycle scan; never apply")
    parser.add_argument("--impact-only", action="store_true", help="emit shadow impact for committed base/head; excludes uncommitted files")
    parser.add_argument("--proposed-path", action="append", default=[], help="unimplemented change; impact-only planning report, always unresolved")
    parser.add_argument("--final", action="store_true", help="strict final documentation gate")
    parser.add_argument("--expected-branch")
    parser.add_argument("--expected-pr")
    args = parser.parse_args()
    if args.tracked_ignored_base is not None:
        if any((args.base, args.index, args.output, args.summary, args.allow_prior_index,
                args.check, args.operational_check, args.final, args.impact_only,
                args.proposed_path, args.lifecycle_scan, args.lifecycle_maintenance,
                args.lifecycle_changed, args.lifecycle_cache_dir, args.lifecycle_link_repair,
                args.lifecycle_offline_review, args.lifecycle_review_plan, args.expected_branch,
                args.expected_pr, args.revision != "HEAD")):
            parser.error("tracked ignored gate is a separate indexed-path check")
        try:
            report = tracked_ignored_report(args.tracked_ignored_base)
            print(json.dumps(report, ensure_ascii=True, sort_keys=True, indent=2))
            return int(bool(report["newly_tracked_ignored"]))
        except (OSError, ValueError, subprocess.CalledProcessError) as exc:
            print(json.dumps({"reason_code": "CHECK_EXECUTION_ERROR", "reason": str(exc)}))
            return 2
    if (sum((args.final, args.check, args.operational_check, args.impact_only, args.lifecycle_scan)) > 1
            or args.proposed_path and not args.impact_only
            or (args.lifecycle_maintenance or args.lifecycle_changed or args.lifecycle_review_plan or args.lifecycle_cache_dir or args.lifecycle_offline_review or args.lifecycle_link_repair) and not args.lifecycle_scan):
        parser.error("planning and release/check modes must run separately")
    if args.lifecycle_scan:
        review_modes=sum(bool(x) for x in (args.lifecycle_review_plan,args.lifecycle_offline_review,args.lifecycle_link_repair,args.lifecycle_maintenance))
        if review_modes>1 or (args.lifecycle_cache_dir and review_modes):
            parser.error("lifecycle review requires one uncached review mode")
        if any((args.base, args.output, args.summary, args.index, args.allow_prior_index,
                args.expected_branch, args.expected_pr, args.revision != "HEAD")):
            parser.error("lifecycle scan uses only the current worktree and writes to stdout")
        try:
            report=worktree_lifecycle_scan(changed_only=args.lifecycle_changed,cache_dir=args.lifecycle_cache_dir)
            if args.lifecycle_maintenance:
                report=lifecycle_maintenance_summary(report)
            elif args.lifecycle_review_plan:
                with args.lifecycle_review_plan.open('rb') as stream:
                    raw=stream.read(256*1024+1)
                if len(raw)>256*1024:
                    raise ValueError('Lifecycle review plan exceeds size limit')
                root=Path(git('rev-parse','--show-toplevel').decode().strip()).resolve()
                report=lifecycle_review_plan(root,report,json.loads(raw))
            elif args.lifecycle_offline_review:
                root=Path(git('rev-parse','--show-toplevel').decode().strip()).resolve()
                report=run_lifecycle_review_adapter(root,report)
            elif args.lifecycle_link_repair:
                root=Path(git('rev-parse','--show-toplevel').decode().strip()).resolve()
                report=lifecycle_link_repair_preview(root,report,*args.lifecycle_link_repair)
            print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))
        except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
            print(json.dumps({"reason_code": "CHECK_EXECUTION_ERROR", "reason": str(exc)}))
            return 2
        return 0
    if args.base is None or args.output is None:
        parser.error("--base and --output are required for the existing audit modes")
    try:
        report = audit(args.revision, args.base, args.index, args.allow_prior_index, args.expected_branch, args.expected_pr)
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        error = {"reason_code":"CHECK_EXECUTION_ERROR", "base":args.base, "head":args.revision,
                 "reason":str(exc), "required_action":governance.ACTIONS["CHECK_EXECUTION_ERROR"]}
        args.output.write_text(json.dumps(error, indent=2) + "\n")
        print(json.dumps(error))
        return 2
    if args.impact_only:
        impact = report.get("governance", {"errors": report["errors"] or ["POLICY_MIGRATION_REQUIRED"]})
        if args.proposed_path:
            impact["proposed_paths"] = sorted(set(args.proposed_path))
            impact["planning_status"] = "IMPACT_UNKNOWN"
            for group in impact.get("groups", []):
                group.update(impact="UNKNOWN", authorized_reviewer_required=True)
                group["reason_codes"] = sorted(set(group["reason_codes"]) | {"IMPACT_UNKNOWN"})
        args.output.write_text(json.dumps(impact, indent=2, sort_keys=True) + "\n")
        return 2 if "errors" in impact else int(bool(args.proposed_path or report["errors"] or
            any(g["impact"] == "UNKNOWN" or g["authorized_reviewer_required"] for g in impact["groups"])))
    if args.operational_check:
        report["operational_errors"] = operational_errors(report)
        report["operational_review_advisories"] = [error for error in report["errors"]
                                                   if error not in report["operational_errors"]]
        report["research_acceptance_verified"] = False
    if args.final:
        report["errors"].extend(final_errors(report))
    args.output.write_text(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    if args.summary:
        args.summary.write_text(render_summary(report), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("pending", "errors", "duplicate_candidates", "unmapped_changed_source", "graphify", "invalid_references", "active_state", "protected_review", "coverage_fingerprint", "coverage_reviewed", "unreviewed_deletions")}, ensure_ascii=False, indent=2))
    if "graph_impact" in report:
        print(json.dumps({"graph_impact": report["graph_impact"]}, ensure_ascii=False, indent=2))
    if args.operational_check:
        print(json.dumps({key: report[key] for key in ("operational_errors", "operational_review_advisories", "research_acceptance_verified")}))
        return int(bool(report["operational_errors"]))
    return 1 if (args.check or args.final) and report["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
