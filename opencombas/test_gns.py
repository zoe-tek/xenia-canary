from pathlib import Path
import concurrent.futures, subprocess, re, tempfile, shlex
root=Path('third_party/GameNetworkingSockets')
src=root/'src'
tmp=tempfile.TemporaryDirectory()
out=Path(tmp.name)
cm=Path('third_party/CMakeLists.txt').read_text().split('add_library(GameNetworkingSockets STATIC')[1]
files=[src/f for f in re.findall(r'\$\{GNS_SRC\}/([\w/.-]+\.c(?:pp)?)\s',cm) if not ('donna' in f or 'bcrypt' in f)]
assert all(f.is_file() for f in files),[str(f) for f in files if not f.is_file()]
subprocess.run(['protoc','-I'+str(src/'common'),'--cpp_out='+str(out),*map(str,(src/'common').glob('steamnetworkingsockets_messages*.proto'))],check=True)
files+=list(out.glob('*.pb.cc'))
def compile_one(f):
 obj=out/(f.name+'.o')
 if obj.exists() and obj.stat().st_mtime>f.stat().st_mtime: return
 cmd=['clang'] if f.suffix=='.c' else ['clang++','-std=c++20']
 cmd+=['-I'+str(d) for d in [root/'include',src,src/'common',src/'public',src/'steamnetworkingsockets',out]]
 cmd+=['-D'+d for d in 'STEAMNETWORKINGSOCKETS_FOREXPORT STEAMNETWORKINGSOCKETS_ENABLE_ICE VALVE_CRYPTO_ENABLE_25519 ENABLE_OPENSSLCONNECTION VALVE_CRYPTO_OPENSSL VALVE_CRYPTO_25519_OPENSSLEVP POSIX LINUX STEAMNETWORKINGSOCKETS_SNP_PARANOIA=1 NDEBUG'.split()]
 with (out/(f.name+'.log')).open('w') as log:
  subprocess.run(cmd+['-O0','-w','-c',str(f),'-o',str(obj)],check=True,stderr=log)
with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(compile_one,files))
print(len(files),'objects compiled')

libs=shlex.split(subprocess.check_output(['pkg-config','--libs','protobuf'],text=True))
subprocess.run(['clang++','-std=c++20','-I'+str(root/'include'),
                '-DSTEAMNETWORKINGSOCKETS_STATIC_LINK','-DPOSIX','-DLINUX',
                'opencombas/pair.cc',*map(str,out.glob('*.o')),'-o',str(out/'pair'),
                *libs,'-lcrypto','-lpthread','-ldl'],check=True)
subprocess.run([str(out/'pair')],check=True,timeout=10)
tmp.cleanup()
