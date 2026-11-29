#include <windows.h>
#include <tlhelp32.h>
#include <wct.h>
#include <chrono>
#include <cstdio>
#include <filesystem>
#include <map>
#include <string>

static long long utc_ms() {
    return std::chrono::duration_cast<std::chrono::milliseconds>(
        std::chrono::system_clock::now().time_since_epoch()).count();
}

static std::map<DWORD, std::wstring> named_workers(DWORD pid) {
    std::map<DWORD, std::wstring> found;
    HANDLE snapshot = CreateToolhelp32Snapshot(TH32CS_SNAPTHREAD, 0);
    if (snapshot == INVALID_HANDLE_VALUE) return found;
    THREADENTRY32 entry{sizeof(entry)};
    for (BOOL more = Thread32First(snapshot, &entry); more; more = Thread32Next(snapshot, &entry)) {
        if (entry.th32OwnerProcessID != pid) continue;
        HANDLE thread = OpenThread(THREAD_QUERY_LIMITED_INFORMATION, FALSE, entry.th32ThreadID);
        if (!thread) continue;
        PWSTR text = nullptr;
        if (SUCCEEDED(GetThreadDescription(thread, &text)) && text) {
            std::wstring name(text);
            if (name.rfind(L"victory-wide-", 0) == 0 || name == L"victory-submit")
                found.emplace(entry.th32ThreadID, name);
            LocalFree(text);
        }
        CloseHandle(thread);
    }
    CloseHandle(snapshot);
    return found;
}

static void sample(FILE* output, HWCT session, DWORD pid, ULONGLONG elapsed) {
    const auto names = named_workers(pid);
    for (const auto& [id, name] : names) {
        WAITCHAIN_NODE_INFO nodes[WCT_MAX_NODE_COUNT]{};
        DWORD count = WCT_MAX_NODE_COUNT;
        BOOL cycle = FALSE;
        const BOOL ok = GetThreadWaitChain(session, 0, 0, id, &count, nodes, &cycle);
        const DWORD error = ok ? 0 : GetLastError();
        std::wstring chain;
        if (ok) {
            for (DWORD i = 0; i < count; ++i) {
                if (i) chain += L"/";
                chain += std::to_wstring(nodes[i].ObjectType) + L":" + std::to_wstring(nodes[i].ObjectStatus);
                if (nodes[i].ObjectType == WctThreadType && nodes[i].ThreadObject.ProcessId == pid) {
                    auto owned = names.find(nodes[i].ThreadObject.ThreadId);
                    chain += L":" + (owned == names.end() ? std::wstring(L"renderer-thread") : owned->second);
                }
            }
        }
        fwprintf(output, L"%lld,%llu,%ls,%lu,%d,%lu,%ls\n", utc_ms(), elapsed, name.c_str(),
                 ok ? count : 0, !!cycle, error, chain.c_str());
    }
    fflush(output);
}

int wmain(int argc, wchar_t** argv) {
    if (argc != 3) return 2;
    const DWORD pid = wcstoul(argv[1], nullptr, 10);
    const std::filesystem::path trial(argv[2]);
    HANDLE process = OpenProcess(SYNCHRONIZE | PROCESS_QUERY_LIMITED_INFORMATION, FALSE, pid);
    if (!process) return 3;
    wchar_t path[MAX_PATH]{};
    DWORD length = MAX_PATH;
    if (!QueryFullProcessImageNameW(process, 0, path, &length) ||
        _wcsicmp(std::filesystem::path(path).filename().c_str(), L"victory.exe") != 0) return 4;
    HWCT session = OpenThreadWaitChainSession(0, nullptr);
    FILE* output = nullptr;
    if (!session || _wfopen_s(&output, (trial / L"worker-waits.csv").c_str(), L"w")) return 5;
    fputws(L"utc_ms,quiet_ms,worker,node_count,cycle,win32_error,type_status_chain\n", output);
    auto changed = GetTickCount64(), last_sample = changed, expiry = changed + 20 * 60 * 1000;
    std::uintmax_t last_size = 0;
    bool armed = false;
    while (GetTickCount64() < expiry && WaitForSingleObject(process, 500) == WAIT_TIMEOUT) {
        std::error_code err;
        if (!armed) {
            auto marker = trial / L"cell-begin-ms.txt";
            if (!std::filesystem::exists(marker, err)) continue;
            FILE* file = nullptr;
            if (_wfopen_s(&file, marker.c_str(), L"r")) continue;
            long long t0 = 0;
            const bool read = fwscanf_s(file, L"%lld", &t0) == 1;
            fclose(file);
            if (!read || utc_ms() - t0 < 65000) continue;
            armed = true;
        }
        const auto size = std::filesystem::file_size(trial / L"frame-times.csv", err);
        if (err) continue;
        const auto now = GetTickCount64();
        if (size != last_size) { last_size = size; changed = now; continue; }
        if (now - changed >= 1650 && now - last_sample >= 2000) {
            sample(output, session, pid, now - changed);
            last_sample = now;
        }
    }
    fclose(output);
    CloseThreadWaitChainSession(session);
    CloseHandle(process);
    return 0;
}
