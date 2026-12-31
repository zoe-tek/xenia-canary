import pathlib,re,os
dirs=[pathlib.Path(d) for d in os.environ['INCLUDE'].split(';')]+[pathlib.Path('src'),pathlib.Path('src/src'),pathlib.Path('src/third_party')]
includes=set()
for folder in ['src/src','src/third_party/GameNetworkingSockets','src/third_party/miniupnp','src/third_party/libcurl']:
 for path in pathlib.Path(folder).rglob('*'):
  if path.suffix in ('.h','.cpp','.cc','.c','.hpp','.rc') and path.is_file():
   includes.update(re.findall(r'^\s*#\s*include\s*[<"]([^>"]+)',path.read_text(errors='ignore'),re.M))
for name in sorted(includes):
 if '..' in name or name.startswith('/') or any((d/name).exists() for d in dirs):continue
 for d in dirs:
  f=d/name.lower()
  if f.is_file() and (d/name).parent.exists():
   (d/name).symlink_to(os.path.relpath(f,(d/name).parent));print(name);break
