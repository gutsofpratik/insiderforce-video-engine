"""Copy the canonical local runtime into a portable skill example, or check for drift."""
from __future__ import annotations
import argparse
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    skill = Path(__file__).resolve().parents[1]
    root = skill.parents[2]
    source = root / 'remotion-test-v2' / 'src'
    destination = skill / 'examples'
    names = [
        'Primitives.tsx', 'TextLayout.ts', 'MotionToolkit.tsx', 'MotionPresets.tsx',
        'PresetMath.ts', 'motionPresets.catalog.json', 'AdvancedMotionMath.ts',
        'AdvancedMotionPresets.tsx', 'advancedPresets.catalog.json',
        'EditorialMotion.tsx', 'editorialPresets.catalog.json', 'MonochromeStage.tsx',
        'ShotTransitions.tsx', 'transitionPresets.catalog.json',
    ]
    missing = [str(source / name) for name in names if not (source / name).is_file()]
    if missing:
        parser.error('Canonical project source unavailable: ' + ', '.join(missing))
    facade = b"// Portable legacy entry point; implementation lives beside this file.\nexport * from './Primitives';\nexport * from './MotionToolkit';\nexport * from './MotionPresets';\nexport * from './AdvancedMotionPresets';\nexport * from './EditorialMotion';\nexport * from './ShotTransitions';\n"
    payloads = {name: (source / name).read_bytes() for name in names}
    payloads['InsiderForcePrimitives.tsx'] = facade
    drift = []
    for name, expected in payloads.items():
        target = destination / name
        if not target.is_file() or target.read_bytes() != expected:
            drift.append(name)
            if not args.check:
                destination.mkdir(parents=True, exist_ok=True)
                target.write_bytes(expected)
    if args.check and drift:
        print('Example drift: ' + ', '.join(drift))
        return 1
    print('Canonical examples match.' if args.check else 'Synced canonical examples: ' + ', '.join(drift or names))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
