# import argparse
# import os
# from elftools.elf.elffile import ELFFile
# from elftools.elf.enums import ENUM_D_TAG, ENUM_E_MACHINE
# from elftools.elf.dynamic import DynamicSection


# # ARCH_MAP = {
# #     ENUM_E_MACHINE['EM_386']: 'x86',
# #     ENUM_E_MACHINE['EM_X86_64']: 'x86_64',
# #     ENUM_E_MACHINE['EM_ARM']: 'armv7',
# #     ENUM_E_MACHINE['EM_AARCH64']: 'aarch64'
# # }
# ARCH_MAP = {
#     3: 'x86',       # EM_386
#     62: 'x86_64',   # EM_X86_64
#     40: 'armv7',    # EM_ARM
#     183: 'aarch64'  # EM_AARCH64
# }
# DT_SONAME = ENUM_D_TAG['DT_SONAME']
# DT_NEEDED = ENUM_D_TAG['DT_NEEDED']

# def get_soname_and_arch(library_path):
#     try:
#         with open(library_path, 'rb') as f:
#             elf = ELFFile(f)
#             machine = elf.header['e_machine']  # This is an integer (e.g., 62)
#             arch = ARCH_MAP.get(machine, 'unknown')  # Use integer key
#             print(f"DEBUG: Machine code for {library_path}: {machine}")  # Debug line
#             arch = ARCH_MAP.get(machine, 'unknown')
#             print(f"DEBUG: Mapped architecture: {arch}")  # Debug line
            
#             # Extract SONAME or fallback to filename
#             soname = None
#             for section in elf.iter_sections():
#                 if isinstance(section, DynamicSection):
#                     for tag in section.iter_tags():
#                         if tag.entry.d_tag == DT_SONAME:
#                             soname = tag.soname
#                             break
#                     if soname:
#                         break
            
#             # If no SONAME, use the filename (e.g., "libc.so.6")
#             if not soname:
#                 soname = os.path.basename(library_path)
            
#             return soname, arch
#     except Exception as e:
#         print(f"Error processing {library_path}: {str(e)}")
#         return None, None
# def scan_executables(directory, target_soname, target_arch):
#     results = []
#     print(f"Scanning {directory} for {target_soname} ({target_arch})...")  # Debug line
#     for root, dirs, files in os.walk(directory):
#         for filename in files:
#             filepath = os.path.join(root, filename)
#             print(f"Checking {filepath}")  # Debug line
#             if not os.path.isfile(filepath):
#                 continue
#             try:
#                 with open(filepath, 'rb') as f:
#                     if f.read(4) != b'\x7fELF':
#                         continue
#                     f.seek(0)
#                     elf = ELFFile(f)
#                     if elf.header['e_machine'] not in ARCH_MAP:
#                         continue
#                     current_arch = ARCH_MAP[elf.header['e_machine']]
#                     if current_arch != target_arch:
#                         continue
#                     if elf.header['e_type'] not in ('ET_EXEC', 'ET_DYN'):
#                         continue
#                     for section in elf.iter_sections():
#                         if isinstance(section, DynamicSection):
#                             needed = []
#                             for tag in section.iter_tags():
#                                 if tag.entry.d_tag == DT_NEEDED:
#                                     needed.append(tag.needed)
#                             if target_soname in needed:
#                                 results.append(filepath)
#                                 break
#             except:
#                 continue
#     return results

# def generate_report(results, directory, output_file):
#     report = {}
#     for (soname, arch), execs in results.items():
#         if arch not in report:
#             report[arch] = {}
#         report[arch][soname] = execs

#     sorted_report = {}
#     for arch in report:
#         sorted_libs = sorted(report[arch].items(), key=lambda x: len(x[1]), reverse=True)
#         sorted_report[arch] = sorted_libs

#     output = [f"Report on dynamic used libraries by ELF executables on {directory}"]
#     for arch in sorted(sorted_report.keys()):
#         output.append(f"---------- {arch} ----------")
#         for soname, execs in sorted_report[arch]:
#             output.append(f"{soname} ({len(execs)} execs)")
#             for path in execs:
#                 output.append(f"-> {path}")
#         output.append("")

#     if output_file:
#         with open(output_file, 'w') as f:
#             f.write('\n'.join(output))
#     else:
#         print('\n'.join(output))

# def main():
#     parser = argparse.ArgumentParser(description='bldd - backward ldd utility', add_help=False)
#     parser.add_argument('libraries', nargs='+', help='Shared library file(s) to check')
#     parser.add_argument('-d', '--directory', default='.', help='Directory to scan (default: current)')
#     parser.add_argument('-o', '--output', help='Output file path')
#     parser.add_argument('-h', '--help', action='store_true', help='Show help')

#     args = parser.parse_args()

#     if args.help:
#         print("Usage: bldd [OPTIONS] LIBRARY...")
#         print("Options:")
#         print("  -d, --directory DIR  Scan directory (default: .)")
#         print("  -o, --output FILE    Output file (default: stdout)")
#         print("  -h, --help           Show help")
#         print("Example: bldd /lib/x86_64-linux-gnu/libc.so.6 -d /usr/bin -o report.txt")
#         return

#     results = {}
#     for lib in args.libraries:
#         soname, arch = get_soname_and_arch(lib)
#         if not soname or not arch:
#             print(f"Skipping invalid library: {lib}")
#             continue
#         execs = scan_executables(args.directory, soname, arch)
#         results[(soname, arch)] = execs

#     generate_report(results, args.directory, args.output)

# if __name__ == '__main__':
#     main()










# import argparse
# import os
# from elftools.elf.elffile import ELFFile
# from elftools.elf.enums import ENUM_E_MACHINE, ENUM_D_TAG
# from elftools.elf.dynamic import DynamicSection


# # Reverse enum mapping: code -> name
# REVERSE_ENUM_E_MACHINE = {v: k for k, v in ENUM_E_MACHINE.items()}

# # Architecture mapping
# ARCH_MAP = {
#     'EM_386': 'x86',
#     'EM_X86_64': 'x86_64',
#     'EM_ARM': 'armv7',
#     'EM_AARCH64': 'aarch64'
# }

# def debug_log(message):
#     print(f"[DEBUG] {message}")

# def get_soname_and_arch(library_path):
#     try:
#         debug_log(f"\nProcessing library: {library_path}")
#         with open(library_path, 'rb') as f:
#             elf = ELFFile(f)
            
#             machine_code = elf.header['e_machine']
#             debug_log(f"Machine code: {machine_code}")
            
#             machine_name = REVERSE_ENUM_E_MACHINE.get(machine_code, 'UNKNOWN')
#             debug_log(f"Machine name: {machine_name}")
            
#             arch = ARCH_MAP.get(machine_name, 'unknown')
#             debug_log(f"Mapped architecture: {arch}")
            
#             # Extract SONAME
#             soname = None
#             for section in elf.iter_sections():
#                 if isinstance(section, DynamicSection):
#                     for tag in section.iter_tags():
#                         if tag.entry.d_tag == ENUM_D_TAG['DT_SONAME']:
#                             soname = tag.soname
#                             break
#                     if soname: break
            
#             if not soname:
#                 soname = os.path.basename(library_path)
#                 debug_log(f"Using filename as SONAME: {soname}")
            
#             return soname, arch
#     except Exception as e:
#         debug_log(f"Error processing library: {str(e)}")
#         return None, None

# def scan_executables(directory, target_soname, target_arch):
#     results = []
#     debug_log(f"\nScanning {directory} for {target_soname} ({target_arch})")
    
#     for root, _, files in os.walk(directory):
#         for filename in files:
#             filepath = os.path.join(root, filename)
#             debug_log(f"\nChecking file: {filepath}")
            
#             if not os.path.isfile(filepath):
#                 debug_log("Skipped: Not a regular file")
#                 continue
            
#             try:
#                 with open(filepath, 'rb') as f:
#                     # Quick ELF check
#                     if f.read(4) != b'\x7fELF':
#                         debug_log("Skipped: Not an ELF file")
#                         continue
#                     f.seek(0)
                    
#                     elf = ELFFile(f)
                    
#                     # Get machine code
#                     machine_code = elf.header['e_machine']
#                     debug_log(f"Machine code: {machine_code}")
                    
#                     # Get machine name
#                     machine_name = ENUM_E_MACHINE.get(machine_code, 'UNKNOWN')
#                     debug_log(f"Machine name: {machine_name}")
                    
#                     # Map to architecture
#                     current_arch = ARCH_MAP.get(machine_name, 'unknown')
#                     debug_log(f"Architecture: {current_arch}")
                    
#                     if current_arch != target_arch:
#                         debug_log(f"Architecture mismatch (target: {target_arch})")
#                         continue
                    
#                     # Check executable type
#                     e_type = elf.header['e_type']
#                     debug_log(f"ELF type: {e_type}")
#                     if e_type not in ['ET_EXEC', 'ET_DYN']:
#                         debug_log("Skipped: Not executable/shared object")
#                         continue
                    
#                     # Check dependencies
#                     needed = []
#                     for section in elf.iter_sections():
#                         if isinstance(section, DynamicSection):
#                             for tag in section.iter_tags():
#                                 if tag.entry.d_tag == ENUM_D_TAG['DT_NEEDED']:
#                                     needed.append(tag.needed)
#                                     debug_log(f"Found dependency: {tag.needed}")
                    
#                     debug_log(f"All dependencies: {needed}")
#                     if target_soname in needed:
#                         debug_log("MATCH FOUND!")
#                         results.append(filepath)
#             except Exception as e:
#                 debug_log(f"Error processing file: {str(e)}")
#                 continue
#     return results

# # Rest of the code (generate_report, main) remains unchanged from previous versions

# def generate_report(results, directory, output_file):
#     report = {}
#     for (soname, arch), execs in results.items():
#         if arch not in report:
#             report[arch] = {}
#         report[arch][soname] = execs

#     # Sort by architecture and usage count
#     sorted_report = {}
#     for arch in report:
#         sorted_libs = sorted(report[arch].items(), 
#                           key=lambda x: len(x[1]), 
#                           reverse=True)
#         sorted_report[arch] = sorted_libs

#     # Generate output
#     output = [f"Report on dynamic used libraries by ELF executables on {directory}"]
#     for arch in sorted(sorted_report.keys()):
#         output.append(f"---------- {arch} ----------")
#         for soname, execs in sorted_report[arch]:
#             output.append(f"{soname} ({len(execs)} execs)")
#             for path in execs:
#                 output.append(f"-> {path}")
#         output.append("")

#     if output_file:
#         with open(output_file, 'w') as f:
#             f.write('\n'.join(output))
#     else:
#         print('\n'.join(output))

# def main():
#     parser = argparse.ArgumentParser(
#         description='bldd - Find executables using specified shared libraries',
#         add_help=False
#     )
#     parser.add_argument('libraries', nargs='+', help='Shared library file(s) to check')
#     parser.add_argument('-d', '--directory', default='.', help='Scan directory (default: current)')
#     parser.add_argument('-o', '--output', help='Output file path')
#     parser.add_argument('-h', '--help', action='store_true', help='Show help')

#     args = parser.parse_args()

#     if args.help:
#         print("Usage: bldd [OPTIONS] LIBRARY...")
#         print("Options:")
#         print("  -d, --directory DIR  Scan directory (default: .)")
#         print("  -o, --output FILE    Output file (default: stdout)")
#         print("  -h, --help           Show this help message")
#         print("\nExample:")
#         print("  bldd /lib/x86_64-linux-gnu/libc.so.6 -d /usr/bin -o report.txt")
#         return

#     results = {}
#     for lib in args.libraries:
#         lib = os.path.realpath(lib)  # Resolve symlinks
#         soname, arch = get_soname_and_arch(lib)
#         if not soname or not arch:
#             print(f"Skipping invalid library: {lib}")
#             continue
#         debug_log(f"\nStarting scan for {soname} ({arch})")
#         execs = scan_executables(args.directory, soname, arch)
#         results[(soname, arch)] = execs

#     generate_report(results, args.directory, args.output)

# if __name__ == '__main__':
#     main()




































# import argparse
# import os
# from elftools.elf.elffile import ELFFile
# from elftools.elf.enums import ENUM_E_MACHINE, ENUM_D_TAG, ENUM_E_TYPE
# from elftools.elf.dynamic import DynamicSection

# # Architecture mapping using integer codes
# ARCH_MAP = {
#     0x03: 'x86',        # EM_386
#     0x3E: 'x86_64',     # EM_X86_64 (62)
#     0x28: 'armv7',      # EM_ARM
#     0xB7: 'aarch64'     # EM_AARCH64
# }

# def debug_log(message):
#     print(f"[DEBUG] {message}")

# def get_arch(machine_code):
#     if isinstance(machine_code, str):
#         code = ENUM_E_MACHINE.get(machine_code, None)
#         return ARCH_MAP.get(code, 'unknown') if code else 'unknown'
#     elif hasattr(machine_code, 'value'):
#         return ARCH_MAP.get(machine_code.value, 'unknown')
#     else:
#         return ARCH_MAP.get(machine_code, 'unknown')

# def get_soname_and_arch(library_path):
#     try:
#         debug_log(f"\nProcessing library: {library_path}")
#         with open(library_path, 'rb') as f:
#             elf = ELFFile(f)
#             machine_code = elf.header['e_machine']
#             arch = get_arch(machine_code)
#             debug_log(f"Machine code resolved: {machine_code} -> {arch}")
            
#             # Extract SONAME
#             soname = None
#             for section in elf.iter_sections():
#                 if isinstance(section, DynamicSection):
#                     for tag in section.iter_tags():
#                         if tag.entry.d_tag == ENUM_D_TAG['DT_SONAME']:
#                             soname = tag.soname
#                             break
#                     if soname: break
            
#             if not soname:
#                 soname = os.path.basename(library_path)
#                 debug_log(f"Using filename as SONAME: {soname}")
            
#             return soname, arch
#     except Exception as e:
#         debug_log(f"Error processing library: {str(e)}")
#         return None, None

# def scan_executables(directory, target_soname, target_arch):
#     results = []
#     for root, _, files in os.walk(directory):
#         for filename in files:
#             filepath = os.path.join(root, filename)
#             debug_log(f"\nChecking file: {filepath}")
            
#             try:
#                 with open(filepath, 'rb') as f:
#                     if f.read(4) != b'\x7fELF':
#                         debug_log("Skipped: Not an ELF file")
#                         continue
#                     f.seek(0)
#                     elf = ELFFile(f)
                    
#                     # Architecture check
#                     machine_code = elf.header['e_machine']
#                     arch = get_arch(machine_code)
#                     if arch != target_arch:
#                         debug_log(f"Architecture mismatch (target: {target_arch}, actual: {arch})")
#                         continue
                    
#                     # FIX: Allow ET_EXEC (2) and ET_DYN (3)
#                     e_type = elf.header['e_type']
#                     if hasattr(e_type, 'value'):
#                         e_type = e_type.value
#                     if e_type not in [2, 3]:  # Hardcoded ET_EXEC and ET_DYN
#                         debug_log(f"Skipped: Not executable/shared object (type: {e_type})")
#                         continue
                    
#                     # Dependency check
#                     needed = []
#                     for section in elf.iter_sections():
#                         if isinstance(section, DynamicSection):
#                             for tag in section.iter_tags():
#                                 d_tag = tag.entry.d_tag
#                                 if hasattr(d_tag, 'value'):
#                                     d_tag = d_tag.value
#                                 if d_tag == ENUM_D_TAG['DT_NEEDED']:
#                                     needed.append(tag.needed)
#                                     debug_log(f"Found dependency: {tag.needed}")
                    
#                     debug_log(f"All dependencies: {needed}")
#                     if target_soname in needed:
#                         debug_log("MATCH FOUND!")
#                         results.append(filepath)
#             except Exception as e:
#                 debug_log(f"Error processing file: {str(e)}")
#                 continue
#     return results
# # Rest of the code (generate_report, main) remains unchanged

# def generate_report(results, directory, output_file):
#     report = {}
#     for (soname, arch), execs in results.items():
#         if arch not in report:
#             report[arch] = {}
#         report[arch][soname] = execs

#     # Sort by architecture and usage count
#     sorted_report = {}
#     for arch in report:
#         sorted_libs = sorted(report[arch].items(), 
#                           key=lambda x: len(x[1]), 
#                           reverse=True)
#         sorted_report[arch] = sorted_libs

#     # Generate output
#     output = [f"Report on dynamic used libraries by ELF executables on {directory}"]
#     for arch in sorted(sorted_report.keys()):
#         output.append(f"---------- {arch} ----------")
#         for soname, execs in sorted_report[arch]:
#             output.append(f"{soname} ({len(execs)} execs)")
#             for path in execs:
#                 output.append(f"-> {path}")
#         output.append("")

#     if output_file:
#         with open(output_file, 'w') as f:
#             f.write('\n'.join(output))
#     else:
#         print('\n'.join(output))

# def main():
#     parser = argparse.ArgumentParser(
#         description='bldd - Find executables using specified shared libraries',
#         add_help=False
#     )
#     parser.add_argument('libraries', nargs='+', help='Shared library file(s) to check')
#     parser.add_argument('-d', '--directory', default='.', help='Scan directory (default: current)')
#     parser.add_argument('-o', '--output', help='Output file path')
#     parser.add_argument('-h', '--help', action='store_true', help='Show help')

#     args = parser.parse_args()

#     if args.help:
#         print("Usage: bldd [OPTIONS] LIBRARY...")
#         print("Options:")
#         print("  -d, --directory DIR  Scan directory (default: .)")
#         print("  -o, --output FILE    Output file (default: stdout)")
#         print("  -h, --help           Show this help message")
#         print("\nExample:")
#         print("  bldd /lib/x86_64-linux-gnu/libc.so.6 -d /usr/bin -o report.txt")
#         return

#     results = {}
#     for lib in args.libraries:
#         lib = os.path.realpath(lib)  # Resolve symlinks
#         soname, arch = get_soname_and_arch(lib)
#         if not soname or not arch:
#             print(f"Skipping invalid library: {lib}")
#             continue
#         debug_log(f"\nStarting scan for {soname} ({arch})")
#         execs = scan_executables(args.directory, soname, arch)
#         results[(soname, arch)] = execs

#     generate_report(results, args.directory, args.output)

# if __name__ == '__main__':
#     main()



















import argparse
import os
from elftools.elf.elffile import ELFFile
from elftools.elf.enums import ENUM_E_MACHINE, ENUM_D_TAG, ENUM_E_TYPE
from elftools.elf.dynamic import DynamicSection

# Architecture mapping using integer codes
ARCH_MAP = {
    0x03: 'i386',        # EM_386
    0x3E: 'x86-64',     # EM_X86_64 (62)
    0x28: 'armv7',      # EM_ARM
    0xB7: 'aarch64'     # EM_AARCH64
}

def debug_log(message):
    print(f"[DEBUG] {message}")

def get_arch(machine_code):
    # Extract the integer value if it's an EnumValue
    code = machine_code.value if hasattr(machine_code, 'value') else machine_code
    return ARCH_MAP.get(code, 'unknown')

def get_soname_and_arch(library_path):
    try:
        debug_log(f"\nProcessing library: {library_path}")
        with open(library_path, 'rb') as f:
            elf = ELFFile(f)
            machine_code = elf.header['e_machine']
            arch = get_arch(machine_code)
            debug_log(f"Machine code resolved: {machine_code} -> {arch}")
            
            # Extract SONAME
            soname = None
            for section in elf.iter_sections():
                if isinstance(section, DynamicSection):
                    for tag in section.iter_tags():
                        if tag.entry.d_tag == ENUM_D_TAG['DT_SONAME']:
                            soname = tag.soname
                            break
                    if soname: break
            
            if not soname:
                soname = os.path.basename(library_path)
                debug_log(f"Using filename as SONAME: {soname}")
            
            return soname, arch
    except Exception as e:
        debug_log(f"Error processing library: {str(e)}")
        return None, None

def scan_executables(directory, target_soname, target_arch):
    results = []
    for root, _, files in os.walk(directory):
        for filename in files:
            filepath = os.path.join(root, filename)
            debug_log(f"\nChecking file: {filepath}")
            
            try:
                with open(filepath, 'rb') as f:
                    if f.read(4) != b'\x7fELF':
                        debug_log("Skipped: Not an ELF file")
                        continue
                    f.seek(0)
                    elf = ELFFile(f)
                    
                    # Architecture check
                    machine_code = elf.header['e_machine']
                    arch = get_arch(machine_code)
                    if arch != target_arch:
                        debug_log(f"Architecture mismatch (target: {target_arch}, actual: {arch})")
                        continue
                    
                    # Check if the file is executable or shared object (ET_EXEC or ET_DYN)
                    e_type = elf.header['e_type']
                    e_type_value = e_type.value if hasattr(e_type, 'value') else e_type
                    if e_type_value not in [2, 3]:  # ET_EXEC and ET_DYN
                        debug_log(f"Skipped: Not executable/shared object (type: {e_type_value})")
                        continue
                    
                    # Dependency check
                    needed = []
                    for section in elf.iter_sections():
                        if isinstance(section, DynamicSection):
                            for tag in section.iter_tags():
                                d_tag = tag.entry.d_tag
                                d_tag_value = d_tag.value if hasattr(d_tag, 'value') else d_tag
                                if d_tag_value == ENUM_D_TAG['DT_NEEDED']:
                                    needed.append(tag.needed)
                                    debug_log(f"Found dependency: {tag.needed}")
                    
                    debug_log(f"All dependencies: {needed}")
                    if target_soname in needed:
                        debug_log("MATCH FOUND!")
                        results.append(filepath)
            except Exception as e:
                debug_log(f"Error processing file: {str(e)}")
                continue
    return results

def generate_report(results, directory, output_file):
    report = {}
    for (soname, arch), execs in results.items():
        if arch not in report:
            report[arch] = {}
        report[arch][soname] = execs

    # Sort by architecture and usage count
    sorted_report = {}
    for arch in report:
        sorted_libs = sorted(report[arch].items(), 
                          key=lambda x: len(x[1]), 
                          reverse=True)
        sorted_report[arch] = sorted_libs

    # Generate output
    output = [f"Report on dynamic used libraries by ELF executables on {directory}"]
    for arch in sorted(sorted_report.keys()):
        output.append(f"---------- {arch} ----------")
        for soname, execs in sorted_report[arch]:
            output.append(f"{soname} ({len(execs)} execs)")
            for path in execs:
                output.append(f"-> {path}")
        output.append("")

    if output_file:
        with open(output_file, 'w') as f:
            f.write('\n'.join(output))
    else:
        print('\n'.join(output))

def main():
    parser = argparse.ArgumentParser(
        description='bldd - Find executables using specified shared libraries'
    )
    parser.add_argument('libraries', nargs='+', help='Shared library file(s) to check')
    parser.add_argument('-d', '--directory', default='.', help='Scan directory (default: current)')
    parser.add_argument('-o', '--output', help='Output file path')

    args = parser.parse_args()

    results = {}
    for lib in args.libraries:
        lib = os.path.realpath(lib)  # Resolve symlinks
        soname, arch = get_soname_and_arch(lib)
        if not soname or not arch:
            print(f"Skipping invalid library: {lib}")
            continue
        debug_log(f"\nStarting scan for {soname} ({arch})")
        execs = scan_executables(args.directory, soname, arch)
        results[(soname, arch)] = execs

    generate_report(results, args.directory, args.output)

if __name__ == '__main__':
    main()