import os
from collections import defaultdict
from elftools.elf.elffile import ELFFile
from elftools.common.exceptions import ELFError

def is_elf_file(file_path):
    try:
        with open(file_path, 'rb') as f:
            return f.read(4) == b'\x7fELF'
    except IOError:
        return False

def get_elf_dependencies(file_path):
    dependencies = []
    try:
        with open(file_path, 'rb') as f:
            elf = ELFFile(f)
            dynamic = elf.get_section_by_name('.dynamic')
            if dynamic:
                for tag in dynamic.iter_tags():
                    if tag.entry.d_tag == 'DT_NEEDED':
                        dependencies.append(tag.needed)
    except (ELFError, IOError):
        pass
    return dependencies

def build_reverse_dependency_map(directory):
    reverse_map = defaultdict(list)
    
    for root, dirs, files in os.walk(directory):
        for file in files:
            full_path = os.path.join(root, file)
            if not is_elf_file(full_path):
                continue
            
            deps = get_elf_dependencies(full_path)
            for dep in deps:
                reverse_map[dep].append(full_path)
    
    return reverse_map

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='Find reverse dependencies in a directory')
    parser.add_argument('directory', help='Directory to scan')
    parser.add_argument('--library', help='Target library (e.g., "libc.so.6")')
    args = parser.parse_args()

    reverse_map = build_reverse_dependency_map(args.directory)

    if args.library:
        print(f"\nFiles depending on {args.library}:")
        for file in reverse_map.get(args.library, []):
            print(f"  - {file}")
    else:
        print("\nAll dependencies and their dependents:")
        for lib, files in reverse_map.items():
            print(f"\n{lib} is used by {len(files)} files:")
            for file in files[:3]:  # Show first 3 files for brevity
                print(f"  - {file}")
            if len(files) > 3:
                print("  ... (and more)")