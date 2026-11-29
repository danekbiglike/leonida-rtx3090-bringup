#include <windows.h>
#include <d3d12.h>
#include <dxgi1_6.h>
#include <wrl/client.h>
#include "nvapi.h"
#include <cstdio>
#include <cwchar>
using Microsoft::WRL::ComPtr;

static NvAPI_Status request(ID3D12Device* device, bool boost) {
    NV_SET_SLEEP_MODE_PARAMS settings{};
    settings.version = NV_SET_SLEEP_MODE_PARAMS_VER;
    settings.bLowLatencyBoost = boost;
    return NvAPI_D3D_SetSleepMode(device, &settings);
}

int main() {
    ComPtr<IDXGIFactory6> factory;
    if (FAILED(CreateDXGIFactory1(IID_PPV_ARGS(&factory)))) return 1;
    ComPtr<IDXGIAdapter1> adapter;
    DXGI_ADAPTER_DESC1 desc{};
    for (UINT i = 0;; ++i) {
        adapter.Reset();
        if (FAILED(factory->EnumAdapterByGpuPreference(i, DXGI_GPU_PREFERENCE_HIGH_PERFORMANCE,
                IID_PPV_ARGS(&adapter)))) return 2;
        if (SUCCEEDED(adapter->GetDesc1(&desc)) && desc.VendorId == 0x10de
                && std::wcsstr(desc.Description, L"3090")) break;
    }
    ComPtr<ID3D12Device> device;
    if (FAILED(D3D12CreateDevice(adapter.Get(), D3D_FEATURE_LEVEL_12_0, IID_PPV_ARGS(&device)))) return 3;
    const auto init = NvAPI_Initialize();
    if (init != NVAPI_OK) { std::printf("initialize=%d\n", init); return 4; }
    NV_GET_SLEEP_STATUS_PARAMS before{};
    before.version = NV_GET_SLEEP_STATUS_PARAMS_VER;
    const auto initial = NvAPI_D3D_GetSleepStatus(device.Get(), &before);
    const auto enabled = request(device.Get(), true);
    NV_GET_SLEEP_STATUS_PARAMS after{};
    after.version = NV_GET_SLEEP_STATUS_PARAMS_VER;
    const auto observed = NvAPI_D3D_GetSleepStatus(device.Get(), &after);
    const auto restored = request(device.Get(), false);
    std::printf("initial=%d original_latency=%u boost_request=%d observed_status=%d latency_with_boost=%u reset_request=%d\n",
        initial, unsigned(before.bLowLatencyMode), enabled, observed, unsigned(after.bLowLatencyMode), restored);
    device.Reset();
    const auto unloaded = NvAPI_Unload();
    std::printf("unload=%d\n", unloaded);
    return initial == NVAPI_OK && enabled == NVAPI_OK && observed == NVAPI_OK && restored == NVAPI_OK ? 0 : 5;
}
