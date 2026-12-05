"""Deterministic source identity selection for the isolated 80-dog showcase.

Read archives without extraction. Source labels are not shelter clinical facts.
The full Sibetan ground truth maps tracklets to individuals; YT-BB-Dog
uses its upstream target directories. A source namespace is not a proof
of biological identity across datasets.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
from PIL import Image

SOURCE_URL = 'https://www.lirmm.fr/YT-BB-Dog_Sibetan/'
DOI = 'https://doi.org/10.1016/j.ecoinf.2025.103547'
LICENSE = 'CC BY 4.0'
VERSION = '2025-10-27'
SEED = 162
TARGET = 80
MAX_PHOTO = 7_000_000
SUFFIXES = {'.jpg', '.jpeg', '.png', '.webp'}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def archive_digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def inspect_archive(path, root, dataset, seed=SEED):
    if dataset not in ('Sibetan', 'YT-BB-Dog'):
        raise ValueError('Unsupported source')
    prefix = PurePosixPath(root)
    if prefix.is_absolute() or '..' in prefix.parts or (not prefix.parts and root != '.'):
        raise ValueError('Explicit dataset root required')
    with ZipFile(path) as archive:
        files = {}
        for entry in archive.infolist():
            member = PurePosixPath(entry.filename)
            if member.is_absolute() or '..' in member.parts or '\\' in entry.filename:
                raise ValueError('Unsafe archive path')
            if entry.is_dir():
                continue
            if entry.filename in files:
                raise ValueError('Duplicate archive member')
            files[entry.filename] = entry
        images = {}
        for name, entry in files.items():
            member = PurePosixPath(name)
            if member.suffix.lower() not in SUFFIXES or not member.is_relative_to(prefix):
                continue
            relative = member.relative_to(prefix)
            if len(relative.parts)==2:
                track=relative.parts[0]
            elif dataset=='YT-BB-Dog' and len(relative.parts)==3 and relative.parts[0] in ('train','test'):
                track='/'.join(relative.parts[:2])
            else:
                raise ValueError('Unexpected source image layout: ' + name)
            images.setdefault(track, []).append(entry)
        if not images:
            raise ValueError('No source images')
        label_hash = None
        if dataset == 'Sibetan':
            gt = files[str(prefix / 'gt_sibetan.json')]
            if gt.file_size > 1_000_000:
                raise ValueError('Ground truth too large')
            raw = archive.read(gt)
            label_hash = digest(raw)
            labels = json.loads(raw)
            if not isinstance(labels, dict) or not labels:
                raise ValueError('Invalid ground truth')
            owners = {}
            for identity, tracks in labels.items():
                if not identity.isdigit() or not isinstance(tracks, list) or not tracks:
                    raise ValueError('Invalid identity mapping')
                for track in tracks:
                    if type(track) is not int or track < 0 or str(track) in owners:
                        raise ValueError('Invalid or repeated tracklet')
                    owners[str(track)] = identity
            if set(owners) != set(images):
                raise ValueError('Ground truth/tracklet mismatch')
        else:
            owners = {track: track.rsplit('/',1)[-1] for track in images}
            if len(set(owners.values()))!=len(owners):
                raise ValueError('Repeated YT-BB-Dog identity across source splits')
            if any('/' in t for t in images) and any('/' not in t for t in images):
                raise ValueError('Mixed split and unsplit YT-BB-Dog layout')
        grouped = {}
        hashes = {}
        invalid = 0
        for track, entries in sorted(images.items()):
            identity = owners[track]
            for entry in sorted(entries, key=lambda e: e.filename):
                if not 0 < entry.file_size <= MAX_PHOTO:
                    invalid += 1
                    continue
                raw = archive.read(entry)
                try:
                    with Image.open(io.BytesIO(raw)) as image:
                        if (image.mode != 'RGB' or image.format not in ('JPEG', 'PNG', 'WEBP')
                                or getattr(image, 'n_frames', 1) != 1
                                or min(image.size) < 32 or image.width * image.height > 24_000_000):
                            raise ValueError('Unsupported crop')
                        image.load()
                except (OSError, ValueError, Image.DecompressionBombError):
                    invalid += 1
                    continue
                sha = digest(raw)
                if sha in hashes:
                    if hashes[sha] != identity:
                        raise ValueError('Identical photo assigned to different source identities')
                    continue
                hashes[sha] = identity
                grouped.setdefault(identity, {}).setdefault(track, []).append(
                    {'member': entry.filename, 'tracklet': track, 'sha256': sha})
    def order(value):
        return digest(f'{seed}:{dataset}:{value}'.encode())
    records = []
    # Prefer held-out YT-BB-Dog source labels; not an independent model test.
    def identity_order(item):
        identity,tracks=item
        split=next(iter(tracks)).split('/')[0]
        return (0 if dataset=='YT-BB-Dog' and split=='test' else 1,order(identity))
    for identity, tracks in sorted(grouped.items(), key=identity_order):
        # Take different tracklets first, then additional frames if necessary.
        queues = [sorted(photos, key=lambda p: order(p['member']))
                  for _, photos in sorted(tracks.items(), key=lambda item: order(item[0]))]
        chosen = []
        while len(chosen) < 3 and any(queues):
            for queue in queues:
                if queue and len(chosen) < 3:
                    chosen.append(queue.pop(0))
        if len(chosen) >= 2:
            records.append({'source_id': dataset + ':' + identity, 'dataset': dataset,
                            'original_identity': identity, 'photos': chosen,
                            'source_split': chosen[0]['tracklet'].split('/')[0] if dataset=='YT-BB-Dog' and '/' in chosen[0]['tracklet'] else None,
                            'source_url': SOURCE_URL, 'license': LICENSE, 'citation': DOI,
                            'license_url': 'https://creativecommons.org/licenses/by/4.0/',
                            'attribution': 'Eugênio Dias Ribeiro Neto et al., Ecological Informatics (2025), DOI '+DOI,
                            'additional_attribution': ('Real, Shlens, Mazzocchi, Pan, Vanhoucke, YouTube-BoundingBoxes, CVPR 2017, https://research.google.com/youtube-bb/' if dataset=='YT-BB-Dog' else None),
                            'dataset_version': VERSION})
    return {'dataset': dataset, 'archive_sha256': archive_digest(path),
            'ground_truth_sha256': label_hash, 'source_identities': len(set(owners.values())),
            'tracklets': len(images), 'eligible_identities': len(records),
            'source_split_counts': {k:sum(t.startswith(k+'/') for t in images) for k in ('train','test')} if dataset=='YT-BB-Dog' else {},
            'unique_valid_photos': len(hashes), 'invalid_photos': invalid}, records


def build_manifest(sibetan, yt=None, *, seed=SEED, partial=False):
    audits = []
    selected = []
    all_hashes = set()
    for dataset, spec in (('Sibetan', sibetan), ('YT-BB-Dog', yt)):
        if spec is None:
            continue
        audit, rows = inspect_archive(*spec, dataset, seed)
        audits.append(audit)
        for row in rows:
            if len(selected) == TARGET:
                break
            # Exact cross-source duplicates cannot establish separate identities.
            photos = {p['sha256'] for p in row['photos']}
            if photos & all_hashes:
                raise ValueError('Selected cross-source photo overlap')
            all_hashes.update(photos)
            selected.append(row)
    if len(selected) != TARGET and not partial:
        raise ValueError(f'Only {len(selected)} eligible identities; {TARGET} required')
    return {'schema': 'bifor-showcase-source-v1', 'seed': seed, 'target': TARGET,
            'complete': len(selected) == TARGET, 'source_audits': audits,
            'cross_dataset_identity_verified': False,
            'records': selected}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sibetan', required=True, type=Path)
    parser.add_argument('--sibetan-root', default='Sibetan')
    parser.add_argument('--yt', type=Path)
    parser.add_argument('--yt-root', default='YT-BB-Dog')
    parser.add_argument('--seed', type=int, default=SEED)
    parser.add_argument('--partial-audit', action='store_true')
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    manifest = build_manifest((args.sibetan, args.sibetan_root),
                              (args.yt, args.yt_root) if args.yt else None,
                              seed=args.seed, partial=args.partial_audit)
    with args.out.open('x', encoding='utf-8') as stream:
        json.dump(manifest, stream, ensure_ascii=False, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps({'selected': len(manifest['records']), 'complete': manifest['complete'],
                      'source_audits': manifest['source_audits']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
