// Comprobador de componente por correlaciones completas entre bits.
// No comparte la fórmula de intercambio, el criterio de actividad ni la cola del motor.
#include <algorithm>
#include <array>
#include <bitset>
#include <fstream>
#include <iostream>
#include <map>
#include <queue>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
constexpr int BITS=192;
using B=bitset<BITS>;
void check(bool b){if(!b)throw runtime_error("Certificado de componente no valido");}
B bits(const string& s,int n) {
    check(int(s.size())==2*n&&count(s.begin(),s.end(),'+')==n&&count(s.begin(),s.end(),'-')==n);
    B x;for(int i=0;i<2*n;i++)x[i]=s[i]=='+';return x;
}
struct Order{
    array<int,BITS> k;
    int m;
    int penalty(const B& a,const B& b,int t,int stop) const{
        int p=0;
        for(int i=0;i<m;i++){
            int l=max(0,int(((a>>k[i])&b).count())-t);
            int r=max(0,int(((b>>k[i])&a).count())-t);
            p+=l*l+r*r;
            if(p>stop)break;
        }
        return p;
    }
    Order(const B& a,const B& b,int n){
        // Solo cambia el orden de las pruebas. Se incluyen los 2(2N−1) desplazamientos.
        m=2*n-1;int importance[BITS];
        for(int i=0;i<m;i++){
            k[i]=i+1;
            importance[i+1]=int(((a>>k[i])&b).count()+((b>>k[i])&a).count());
        }
        sort(k.begin(),k.begin()+m,[&](int i,int j){return importance[i]>importance[j];});
    }
};
int main(int argc,char**argv){
    check(argc==5);
    const int t=stoi(argv[1]),cap=stoi(argv[2]);
    ifstream in(argv[3]),list(argv[4]);string root,s;check(bool(in>>root));
    const int n=root.size()/2;
    check(n>=1&&n<=BITS/2&&t>=1&&t<n&&cap>=0&&cap<=100);
    B mask;for(int i=0;i<2*n;i++)mask.set(i);
    map<string,int> ids;vector<string> words;
    while(list>>s){bits(s,n);check(ids.emplace(s,int(words.size())).second);words.push_back(s);}
    check(ids.count(root)==1&&!list.bad());
    const auto& index=ids;
    vector<vector<int>> edges(words.size());
    vector<int> value(words.size());
    int nearest=10000000,num=words.size(),invalid=0,source=ids.at(root);
    #ifdef _OPENMP
    #pragma omp parallel for schedule(dynamic,64) reduction(+:invalid) reduction(min:nearest)
    #endif
    for(int i=0;i<num;i++){
        string z=words[i];B a=bits(z,n),b=a^mask;
        Order order(a,b,n);
        value[i]=order.penalty(a,b,t,cap);
        if(value[i]>cap)invalid++;
        for(int u=0;u<2*n;u++)if(a[u])for(int v=0;v<2*n;v++)if(b[v]){
            a.flip(u);a.flip(v);b.flip(u);b.flip(v);
            int q=order.penalty(a,b,t,i==source?10000000:cap);
            a.flip(u);a.flip(v);b.flip(u);b.flip(v);
            if(i==source)nearest=min(nearest,q);
            if(q>cap)continue;
            swap(z[u],z[v]);
            auto pos=index.find(z);
            if(pos==index.end())invalid++;else edges[i].push_back(pos->second);
            swap(z[u],z[v]);
        }
    }
    check(!invalid);
    vector<bool> seen(num);queue<int> todo;todo.push(source);seen[source]=true;
    int done=0;map<int,int> hist;long long arcs=0;
    while(!todo.empty()){
        int i=todo.front();todo.pop();done++;hist[value[i]]++;arcs+=edges[i].size();
        for(int j:edges[i])if(!seen[j]){seen[j]=true;todo.push(j);}
    }
    check(done==num&&arcs%2==0);
    cout<<"N="<<n<<" T="<<t<<" CAP="<<cap<<" ROOT_P="<<value[source]<<" MIN_NEIGHBOR="<<nearest
        <<" REACHED="<<done<<" SWAPS="<<1LL*done*n*n<<" ARCS="<<arcs<<" EDGES="<<arcs/2<<"\n";
    for(auto [p,c]:hist)cout<<"P="<<p<<" COUNT="<<c<<"\n";
    cout<<"CLOSURE PASS\n";
}
