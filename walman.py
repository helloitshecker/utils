import os
import shutil
import hashlib
import argparse
from pathlib import Path
from sys import exit

# filters
imgfilter = lambda file: file.suffix.lower() in {'.jpg', '.jpeg', '.png', '.exr', '.webp'} 
dirfilter = lambda path: path.is_dir() and not path.name.startswith('.')
notexistsfilter = lambda path: not path.exists()

def listdir(path):
    path = Path(path)
    return list(path.iterdir())

def list_all(parent, collector):
    parent = Path(parent)

    files = list(filter(imgfilter, listdir(parent)))
    folders = list(filter(dirfilter, listdir(parent)))

    collector.extend(files)

    for folder in folders:
        list_all(folder, collector)

def hash_all(files, out):
    for file in files:
        with open(file, "rb") as f:
            file_hash = hashlib.file_digest(f, "sha256").hexdigest()
            out.append(Path(f"{file_hash}{file.suffix.lower()}"))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description = "A Wallpaper handling utility")
    parser.add_argument("source", type=Path, help="Path for where to find wallpapers")
    parser.add_argument("dest", type=Path, help="Path for where to output wallpapers")
    parser.add_argument("-y", "--yes", action="store_true", help="Skips verification")
    parser.add_argument("-a", "--algo", default="sha256", choices=["sha256", "md5", "sha1"], help="Hash algorithm")
    parser.add_argument("-s", "--silent", action="store_true", help="No output")
    parser.add_argument("-m", "--move", action="store_true", help="Moves instead of copy")

    args = parser.parse_args()

    if not args.source.is_dir():
        parser.error(f"Source directory not found: {args.source}")

    args.dest.mkdir(parents=True, exist_ok=True)

    sources = []
    outputs = []
    list_all(args.source, sources)
    hash_all(sources, outputs)
    outputs = [args.dest / output for output in outputs]

    final = zip(sources, outputs)
    final = [(source, dest) for source, dest in final if not dest.exists()]

    user = args.yes or args.silent

    if final == []:
        if not args.silent:
            print("No changes to be made!")
        exit(0)
    if not args.silent:
        print("Changes to be made:")
        for source, dest in final:
            print(end=f"{source} -> {dest}\n")
        if not args.yes:
            user = input("Would you like to make changes (Y/n):")
            if user == '':
                user = True
            elif user == 'y' or user == 'Y':
                user = True
            elif user == 'n' or user == 'N':
                user = False
            else:
                user = None
    if user == None:
        print("Invalid Input!")
        exit(-1)
    elif not user:
        if not args.silent:
            print("Operation cancelled!")
        exit(0)
    elif user:
        if args.move:
            if not args.silent:
                print("Continuing with operation: Move")
            for source, dest in final:
                shutil.move(source, dest)
        else:
            if not args.silent:
                print("Continuing with operation: Copy")
            for source, dest in final:
                shutil.copy2(source, dest)

    if list(filter(notexistsfilter, outputs)) == []:
        if not args.silent:
            print("Operation completed sucessfully")
        exit(0)
    else:
        if not args.silent:
            print("Operation failed!")
        exit(-2)
