#include <steam/steamnetworkingsockets.h>
#include <steam/isteamnetworkingsockets.h>
#include <cstdio>
#include <cstring>
#include <thread>
#include <chrono>
extern "C" void Xenia_GNS_SetLocalAddrAllowlist(const SteamNetworkingIPAddr*,int);
extern "C" void Xenia_GNS_SetIPv6Allowed(bool);
int main() {
  SteamNetworkingErrMsg err{};
  if (!GameNetworkingSockets_Init(nullptr,err)) {puts(err);return 1;}
  Xenia_GNS_SetIPv6Allowed(false);
  Xenia_GNS_SetLocalAddrAllowlist(nullptr,0);
  auto s=SteamNetworkingSockets();
  HSteamNetConnection a,b;
  if(!s->CreateSocketPair(&a,&b,false,nullptr,nullptr)) return 2;
  for(int i=0;i<2;++i){
    const char* payload=i?"reply":"request";
    if(s->SendMessageToConnection(i?b:a,payload,strlen(payload)+1,
       k_nSteamNetworkingSend_ReliableNoNagle,nullptr)!=k_EResultOK) return 3;
    SteamNetworkingMessage_t* m=nullptr;
    for(int n=0;n<200 && !m;++n){
      s->RunCallbacks();
      s->ReceiveMessagesOnConnection(i?a:b,&m,1);
      if(!m)std::this_thread::sleep_for(std::chrono::milliseconds(5));
    }
    if(!m || m->m_cbSize!=int(strlen(payload)+1) ||
       memcmp(m->m_pData,payload,m->m_cbSize)) return 4;
    m->Release();
  }
  s->CloseConnection(a,0,nullptr,false);
  s->CloseConnection(b,0,nullptr,false);
  GameNetworkingSockets_Kill();
  puts("PASS in-process GNS request and reply");
}
