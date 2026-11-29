#include <d3d12.h>
#include <dxgi1_6.h>
#include "nvapi.h"

extern "C" int victory_request_device_boost(IUnknown* device, int enabled) {
    // Keep the NVAPI client alive while this D3D12 device is in use.
    static const NvAPI_Status init = NvAPI_Initialize();
    if (init != NVAPI_OK) return init;
    NV_SET_SLEEP_MODE_PARAMS settings{};
    settings.version = NV_SET_SLEEP_MODE_PARAMS_VER;
    settings.bLowLatencyBoost = enabled != 0;
    return NvAPI_D3D_SetSleepMode(device, &settings);
}
