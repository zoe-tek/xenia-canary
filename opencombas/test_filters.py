"""Test real squad search functions against in-memory properties."""
from pathlib import Path
import subprocess
import tempfile
import os

src = (Path(__file__).resolve().parents[1] / 'src/xenia/kernel/xsession.cc').read_text()
start = src.index('enum class SearchCompareOp')
end = src.index('}  // namespace', start)
code = r"""
#include <cstdint>
#include <cassert>
#include <cstring>
#include <vector>
struct Memory { template<typename T> T TranslateVirtual(uint32_t) {return nullptr;} };
namespace xam {
enum class X_USER_DATA_TYPE { INT32, INT64, DOUBLE, FLOAT, WSTRING, BINARY, DATETIME };
struct X_USER_DATA {
 X_USER_DATA_TYPE type{};
 union { int32_t s32; uint32_t u32; int64_t s64; uint64_t filetime; float f32;
         double f64; struct {uint32_t size,ptr;} binary; } data{};
};
struct Property {
 X_USER_DATA value{};
 auto get_data() const {return &value;}
 std::vector<uint8_t> get_extended_data() const {return {};}
};
}
""" + src[start:end] + r"""
int main(){
  auto match=[](uint32_t id,int stored,int query){
    xam::Property p; p.value.data.s32=stored;
    xam::X_USER_DATA q{}; q.data.s32=query;
    return CompareStoredToSearch(p,q,GetPropertySearchOp(id),nullptr);
  };
  assert(match(0x1000003C,1,20) && match(0x1000003C,20,20));
  assert(!match(0x1000003C,21,20));
  assert(!match(0x10000042,1,18) && match(0x10000042,18,18));
  assert(match(0x10000042,18,1));
  assert(!match(123,1,2) && match(123,2,2));
  assert(IsPairedHopperSlot(0x20000001) && IsPairedHopperSlot(0x20000002));
  assert(!IsPairedHopperSlot(0x20000003));
  xam::X_USER_DATA q{}; q.type=xam::X_USER_DATA_TYPE::INT64; q.data.filetime=0;
  assert(IsWildcardSearchProperty(q));
  q.data.filetime=1ull<<40; assert(!IsWildcardSearchProperty(q));
}
"""
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / 'filter.cc'
    path.write_text(code)
    exe = path.with_suffix('.exe')
    subprocess.run([os.getenv('CXX','clang++'), '-std=c++20', str(path), '-o', str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
print('PASS squad size, rank, equality, hopper slots and wildcard')
