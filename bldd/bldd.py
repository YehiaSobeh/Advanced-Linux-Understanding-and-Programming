import os
import argparse
from collections import defaultdict
from elftools.elf.elffile import ELFFile
from elftools.common.exceptions import ELFError
import struct

def is_elf_file(file_path):
    try:
        with open(file_path, 'rb') as f:
            return f.read(4) == b'\x7fELF'
    except IOError:
        return False


def get_elf_architecture(file_path):
    """
    Detects the architecture of an ELF file.
    
    Args:
        file_path (str): Path to the ELF file
        
    Returns:
        str: Architecture name or 'Unknown' format if not recognized
        
    Raises:
        IOError: If file cannot be opened
        ValueError: If file is not a valid ELF
    """
    try:
        with open(file_path, 'rb') as f:
            # Read ELF header (first 20 bytes)
            header = f.read(20)
            if len(header) < 20:
                raise ValueError("File too small to be an ELF")

            # Check ELF magic number
            if header[0:4] != b'\x7fELF':
                raise ValueError("Not an ELF file")

            # Determine endianness from EI_DATA byte
            ei_data = header[0x05]
            if ei_data == 1:
                endian = '<'  # little-endian
            elif ei_data == 2:
                endian = '>'  # big-endian
            else:
                raise ValueError("Invalid data encoding in ELF header")

            # Extract e_machine value (2 bytes at offset 0x12)
            e_machine = struct.unpack_from(f'{endian}H', header, 0x12)[0]

            # Mapping of common architecture codes
            arch_map = {
                3: 'x86',
                62: 'x86_64',
                40: 'ARM',
                183: 'ARM64',
                8: 'MIPS',
                243: 'RISC-V',
                20: 'PowerPC',
                21: 'PowerPC64',
                195: 's390x',
                50: 'IA-64',
                22: 'SPARC',
                2: 'SPARC32PLUS',
                18: 'SPARCV9',
                43: 'AVR',
                106: 'Alpha',
                113: 'M32R',
                140: 'PARISC',
                144: 'OpenRISC',
                188: 'ARC',
                247: 'Berkeley Packet Filter',
  
            }

            return arch_map.get(e_machine, f'Unknown architecture (0x{e_machine:X})')

    except IOError as e:
        raise IOError(f"Could not open file: {e}") from e
    except struct.error as e:
        raise ValueError("Error parsing ELF header") from e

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

def build_reverse_map(directory):
    reverse_map = defaultdict(lambda: defaultdict(list))
    arch_counts = defaultdict(int)

    for root, dirs, files in os.walk(directory):
        for file in files:
            full_path = os.path.join(root, file)
            if not is_elf_file(full_path):
                continue
            
            arch = get_elf_architecture(full_path)
            deps = get_elf_dependencies(full_path)
            
            for dep in deps:
                reverse_map[arch][dep].append(full_path)
                arch_counts[arch] += 1

    return reverse_map, arch_counts

def generate_report(reverse_map, output_file, max_examples=5):
    report = []
    
    # Common architecture display order
    display_order = [
        'i386 (x86)',
        'x86-64',
        'ARM',
        'ARM64',
        'Unknown'
    ]

    with open(output_file, 'w') as f:
        # Header
        f.write("Report on dynamic used libraries by ELF executables\n")
        f.write("=" * 60 + "\n\n")

        # Process architectures in specified order
        for arch in display_order:
            if arch not in reverse_map or not reverse_map[arch]:
                continue
                
            f.write(f"{'-' * 10} {arch} {'-' * (45 - len(arch))}\n")
            
            # Sort libraries by usage count (descending)
            sorted_libs = sorted(reverse_map[arch].items(), 
                               key=lambda x: len(x[1]), 
                               reverse=True)

            for lib, paths in sorted_libs:
                count = len(paths)
                f.write(f"{lib} ({count} execs)\n")
                
                # Show first N examples
                for path in paths[:max_examples]:
                    f.write(f"-> {path}\n")
                
                # Show remaining count if applicable
                if count > max_examples:
                    remaining = count - max_examples
                    f.write(f"-> ... and {remaining} more\n")
                
                f.write("\n")

        # Handle other architectures
        other_archs = set(reverse_map.keys()) - set(display_order)
        for arch in other_archs:
            if not reverse_map[arch]:
                continue
                
            f.write(f"{'-' * 10} {arch} {'-' * (45 - len(arch))}\n")
            
            sorted_libs = sorted(reverse_map[arch].items(),
                               key=lambda x: len(x[1]), 
                               reverse=True)

            for lib, paths in sorted_libs:
                f.write(f"{lib} ({len(paths)} execs)\n")
                for path in paths[:max_examples]:
                    f.write(f"-> {path}\n")
                if len(paths) > max_examples:
                    f.write(f"-> ... and {len(paths)-max_examples} more\n")
                f.write("\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Reverse dependency analyzer')
    parser.add_argument('directory', help='Directory to scan')
    parser.add_argument('-o', '--output', default='dependency_report.txt',
                      help='Output file name')
    args = parser.parse_args()

    if not os.path.isdir(args.directory):
        print(f"Error: {args.directory} is not a valid directory")
        exit(1)

    reverse_map, arch_counts = build_reverse_map(args.directory)
    generate_report(reverse_map, args.output)

    print(f"Report generated successfully: {args.output}")



    # pip3 install pyelftools
    # python3 bldd.py /usr/bin -o my_report.txt