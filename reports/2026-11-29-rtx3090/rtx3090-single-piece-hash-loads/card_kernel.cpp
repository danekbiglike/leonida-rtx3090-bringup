#include "gpu_fixture.hpp"

namespace {
constexpr UINT dispatches = 64;
constexpr UINT pieceBytes = 65536;
constexpr UINT maxPieces = dispatches * 16;
constexpr UINT dataBytes = maxPieces * pieceBytes;
const std::array<std::string, 3> names = {"eight", "compact", "single32"};

ComPtr<ID3D12Resource> upload(Gpu& gpu, const std::vector<UINT>& words) {
    D3D12_HEAP_PROPERTIES hp{};
    hp.Type = D3D12_HEAP_TYPE_UPLOAD;
    hp.CreationNodeMask = hp.VisibleNodeMask = 1;
    D3D12_RESOURCE_DESC rd{};
    rd.Dimension = D3D12_RESOURCE_DIMENSION_BUFFER;
    rd.Width = words.size()*sizeof(UINT);
    rd.Height = rd.MipLevels = rd.DepthOrArraySize = rd.SampleDesc.Count = 1;
    rd.Layout = D3D12_TEXTURE_LAYOUT_ROW_MAJOR;
    ComPtr<ID3D12Resource> up;
    check(gpu.device->CreateCommittedResource(&hp, D3D12_HEAP_FLAG_NONE, &rd,
          D3D12_RESOURCE_STATE_GENERIC_READ, nullptr, IID_PPV_ARGS(&up)));
    void* mapped = nullptr;
    const D3D12_RANGE none{0,0};
    check(up->Map(0,&none,&mapped));
    std::memcpy(mapped,words.data(),rd.Width);
    up->Unmap(0,nullptr);
    auto device = gpu.resource(rd.Width);
    gpu.transition(device.Get(),D3D12_RESOURCE_STATE_UNORDERED_ACCESS,D3D12_RESOURCE_STATE_COPY_DEST);
    gpu.list->CopyResource(device.Get(),up.Get());
    gpu.transition(device.Get(),D3D12_RESOURCE_STATE_COPY_DEST,D3D12_RESOURCE_STATE_NON_PIXEL_SHADER_RESOURCE);
    gpu.submit();
    return device;
}

void run(const std::filesystem::path& dir) {
    Gpu gpu;
    std::vector<UINT> words(dataBytes/4);
    UINT seed=0x23ac399;
    for (auto& w:words) { seed=1664525*seed+1013904223; w=seed; }
    auto before=upload(gpu,words);
    for (UINT p=0;p<maxPieces;p+=2) words[p*(pieceBytes/4)+1037] ^= 0xf00d1234;
    auto after=upload(gpu,words);
    auto hashes=gpu.resource(maxPieces*16);
    auto flags=gpu.resource(maxPieces*8);
    auto readback=gpu.resource(maxPieces*24+32,false,true);
    ComPtr<ID3D12QueryHeap> heap;
    const D3D12_QUERY_HEAP_DESC desc{D3D12_QUERY_HEAP_TYPE_TIMESTAMP,4,0};
    check(gpu.device->CreateQueryHeap(&desc,IID_PPV_ARGS(&heap)));
    ComPtr<ID3D12RootSignature> root;
    std::array<ComPtr<ID3D12PipelineState>,3> pipelines;
    for (size_t v=0;v<names.size();++v) {
        std::ifstream f(dir/(names[v]+".hlsl"));
        if(!f) throw std::runtime_error("Missing input shader");
        auto blob=compile(std::string{std::istreambuf_iterator<char>(f),{}},"main");
        std::ofstream binary(dir/(names[v]+".dxbc"),std::ios::binary);
        binary.write(static_cast<const char*>(blob->GetBufferPointer()),blob->GetBufferSize());
        if(!binary) throw std::runtime_error("Could not save compiled DXBC for identification");
        if(!root) check(gpu.device->CreateRootSignature(0,blob->GetBufferPointer(),blob->GetBufferSize(),IID_PPV_ARGS(&root)));
        D3D12_COMPUTE_PIPELINE_STATE_DESC pd{};
        pd.pRootSignature=root.Get();
        pd.CS={blob->GetBufferPointer(),blob->GetBufferSize()};
        check(gpu.device->CreateComputePipelineState(&pd,IID_PPV_ARGS(&pipelines[v])));
    }
    std::printf("pieces_per_dispatch,skew,round,kernel,hash_us,compare_us,update_us,verified_bytes\n");
    for (UINT group: {1u,2u,4u,8u,16u}) for(UINT skew: {0u,16u,4096u,32784u,60000u}) {
        const UINT count=group*dispatches;
        std::vector<BYTE> reference(count*24);
        for(int round=-1;round<12;++round) for(UINT order=0;order<3;++order) {
            const UINT v=(order+static_cast<UINT>(round+1))%3;
            auto* list=gpu.list.Get();
            list->SetPipelineState(pipelines[v].Get());
            list->SetComputeRootSignature(root.Get());
            list->SetComputeRootUnorderedAccessView(2,hashes->GetGPUVirtualAddress());
            list->SetComputeRootUnorderedAccessView(3,flags->GetGPUVirtualAddress());
            list->EndQuery(heap.Get(),D3D12_QUERY_TYPE_TIMESTAMP,0);
            for(UINT mode=0;mode<3;++mode) {
                list->SetComputeRootShaderResourceView(1,(mode ? after : before)->GetGPUVirtualAddress());
                for(UINT j=0;j<dispatches;++j) {
                    const UINT first=j*group;
                    const UINT parameters[]={first,skew,count*pieceBytes,group,(first+(mode==2 ? count : 0))*4,mode};
                    list->SetComputeRoot32BitConstants(0,6,parameters,0);
                    list->Dispatch(group,1,1);
                }
                gpu.barrier();
                list->EndQuery(heap.Get(),D3D12_QUERY_TYPE_TIMESTAMP,mode+1);
            }
            gpu.transition(hashes.Get(),D3D12_RESOURCE_STATE_UNORDERED_ACCESS,D3D12_RESOURCE_STATE_COPY_SOURCE);
            gpu.transition(flags.Get(),D3D12_RESOURCE_STATE_UNORDERED_ACCESS,D3D12_RESOURCE_STATE_COPY_SOURCE);
            list->CopyBufferRegion(readback.Get(),0,hashes.Get(),0,count*16);
            list->CopyBufferRegion(readback.Get(),count*16,flags.Get(),0,count*8);
            list->ResolveQueryData(heap.Get(),D3D12_QUERY_TYPE_TIMESTAMP,0,4,readback.Get(),count*24);
            gpu.transition(hashes.Get(),D3D12_RESOURCE_STATE_COPY_SOURCE,D3D12_RESOURCE_STATE_UNORDERED_ACCESS);
            gpu.transition(flags.Get(),D3D12_RESOURCE_STATE_COPY_SOURCE,D3D12_RESOURCE_STATE_UNORDERED_ACCESS);
            gpu.submit();
            BYTE* p=nullptr;
            const D3D12_RANGE range{0,count*24u+32u}, none{0,0};
            check(readback->Map(0,&range,reinterpret_cast<void**>(&p)));
            // Edits at byte 4148 lie inside their original piece at both skews.
            for(UINT i=0;i<count;++i) for(UINT phase=0;phase<2;++phase) {
                UINT value; std::memcpy(&value,p+16*count+4*(phase*count+i),4);
                if((value&1u)!=(i%2==0)) throw std::runtime_error("Incorrect changed-piece flag");
            }
            if(round==-1 && order==0) std::memcpy(reference.data(),p,reference.size());
            else if(std::memcmp(p,reference.data(),reference.size())) throw std::runtime_error("GPU result differs from reference");
            UINT64 t[4]; std::memcpy(t,p+count*24,32);readback->Unmap(0,&none);
            if(!(t[3]>t[2] && t[2]>t[1] && t[1]>t[0])) throw std::runtime_error("Invalid GPU timestamps");
            const double us=1e6/gpu.frequency;
            if(round>=0) std::printf("%u,%u,%d,%s,%.3f,%.3f,%.3f,%u\n",group,skew,round,names[v].c_str(),
                                     (t[1]-t[0])*us,(t[2]-t[1])*us,(t[3]-t[2])*us,count*24);
        }
    }
}
}

int wmain(int argc,wchar_t** argv) {
    if(argc!=2) return 2;
    try { run(argv[1]); return 0; }
    catch(const std::exception& e) { std::fprintf(stderr,"%s\n",e.what()); return 1; }
}
