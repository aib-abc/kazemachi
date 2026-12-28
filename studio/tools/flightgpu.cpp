// Request the discrete adapter for this renderer only, on Optimus workstations.
extern "C" __declspec(dllimport) int Py_Main(int,wchar_t**);
extern "C" {
__declspec(dllexport) unsigned long NvOptimusEnablement = 1;
__declspec(dllexport) int AmdPowerXpressRequestHighPerformance = 1;
}
int wmain(int argc,wchar_t **argv) {
    wchar_t py[]=L"python.exe";
    auto run=Py_Main;
    argv[0]=py;
    return run(argc,argv);
}
