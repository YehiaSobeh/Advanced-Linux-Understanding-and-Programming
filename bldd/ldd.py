import os
import subprocess
from elftools.elf.elffile import ELFFile
from elftools.common.exceptions import ELFError

def is_elf_file(file_path):
    """Check if a file is an ELF executable or shared library"""
    try:
        with open(file_path, 'rb') as f:
            return f.read(4) == b'\x7fELF'
    except IOError:
        return False

def get_elf_dependencies(file_path):
    """Get dependencies of an ELF file using pyelftools"""
    dependencies = []
    try:
        with open(file_path, 'rb') as f:
            elf = ELFFile(f)
            
            # Check for dynamic section
            dynamic = elf.get_section_by_name('.dynamic')
            if not dynamic:
                return []
            
            # Extract dependencies from DT_NEEDED entries
            for tag in dynamic.iter_tags():
                if tag.entry.d_tag == 'DT_NEEDED':
                    dependencies.append(tag.needed)
    except (ELFError, IOError):
        pass
    return dependencies

def check_directory_dependencies(directory):
    """Check dependencies for all ELF files in a directory"""
    results = {}
    
    for root, dirs, files in os.walk(directory):
        for file in files:
            full_path = os.path.join(root, file)
            
            if not is_elf_file(full_path):
                continue
            
            deps = get_elf_dependencies(full_path)
            if deps:
                results[full_path] = deps
    
    return results

def print_dependencies(results):
    """Print the dependency results"""
    for file, deps in results.items():
        print(f"\nFile: {file}")
        print("Dependencies:")
        for dep in deps:
            print(f"  - {dep}")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Check ELF file dependencies in a directory')
    parser.add_argument('directory', help='Directory to scan')
    args = parser.parse_args()
    
    if not os.path.isdir(args.directory):
        print(f"Error: {args.directory} is not a valid directory")
        exit(1)
    
    results = check_directory_dependencies(args.directory)
    
    if not results:
        print("No ELF files with dependencies found")
    else:
        print(f"Found {len(results)} ELF files with dependencies:")
        print_dependencies(results)