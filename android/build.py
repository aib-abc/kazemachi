"""Local, offline Android package builder. Run python android/build.py from the project directory."""
import argparse
import ctypes
from ctypes import wintypes
import hashlib
from pathlib import Path
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

ROOT = Path(__file__).resolve().parent
GAME = ROOT.parent / "game"
OUT = ROOT / "build"
SIGNING = ROOT / ".local-signing"
SDK = Path(os.environ.get("KAZEMI_SDK", "E:/dsh-android/sdk"))
JDK = Path(os.environ.get("KAZEMI_JDK", "E:/dsh-android/jdk/jdk-17.0.20.1+1"))
BUILD = SDK / "build-tools" / "34.0.0"
PLATFORM = SDK / "platforms" / "android-34" / "android.jar"
TMP = Path(os.environ.get("KAZEMI_WORK", "E:/KazemiBuild_TMP"))
JAVA = JDK / "bin" / "java.exe"
KEY = "kazemi"
SECRET = "KAZEMI_EPHEMERAL_SIGNING_PASSWORD"
APP = "town.kazemi.explore"


def dpapi(data, protect):
    """Lock the signing passphrase to the current Windows user account."""
    class Blob(ctypes.Structure):
        _fields_ = [("length", wintypes.DWORD), ("buffer", ctypes.c_void_p)]

    buffer = ctypes.create_string_buffer(data, len(data))
    before = Blob(len(data), ctypes.addressof(buffer))
    after = Blob()
    lib = ctypes.WinDLL("crypt32", use_last_error=True)
    call = lib.CryptProtectData if protect else lib.CryptUnprotectData
    success = call(ctypes.byref(before), None, None, None, None, 1, ctypes.byref(after))
    if not success:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        return ctypes.string_at(after.buffer, after.length)
    finally:
        ctypes.windll.kernel32.LocalFree(ctypes.c_void_p(after.buffer))


def run(work, *args, env=None):
    result = subprocess.run([str(a) for a in args], cwd=work, env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log = result.stdout.decode("utf-8", errors="replace").replace("\r\n", "\n")
    if result.returncode:
        raise RuntimeError(f"{Path(args[0]).name} exited {result.returncode}\n{log}")
    return log


def signer(work):
    SIGNING.mkdir(exist_ok=True)
    ks = SIGNING / "kazemi.p12"
    token = SIGNING / "password.dpapi"
    if token.exists() != ks.exists():
        raise RuntimeError("Signing files incomplete. Restore the original pair before building.")
    if token.exists():
        secret = dpapi(token.read_bytes(), False).decode("ascii")
    else:
        secret = secrets.token_urlsafe(32)
        encrypted = dpapi(secret.encode("ascii"), True)
        run(work, JDK / "bin" / "keytool.exe", "-genkeypair", "-alias", KEY,
            "-keystore", "new.p12", "-storetype", "PKCS12",
            "-keyalg", "RSA", "-keysize", "3072", "-validity", "10950",
            "-sigalg", "SHA256withRSA", "-dname", "CN=Kazemi Offline Game",
            "-storepass:env", SECRET, "-keypass:env", SECRET, "-noprompt",
            env={**os.environ, SECRET: secret})
        with ks.open("xb") as stream:
            stream.write((work / "new.p12").read_bytes())
        with token.open("xb") as stream:
            stream.write(encrypted)
    return ks, secret


def assemble(work, smoke):
    shutil.copytree(ROOT / "src", work / "src")
    shutil.copytree(ROOT / "res", work / "res")
    shutil.copyfile(ROOT / "AndroidManifest.xml", work / "AndroidManifest.xml")
    icon = work / "res" / "drawable-nodpi"
    icon.mkdir(exist_ok=True)
    if smoke:
        (icon / "scene.xml").write_text(
            '<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">'
            '<solid android:color="#101b2e"/></shape>', encoding="utf-8")
        content = work / "test-game"
        content.mkdir()
        (content / "index.html").write_text(
            '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            '<style>body{background:#172d43;color:white;font-size:17px;font-family:monospace}</style>'
            '<h2>Kazemi WebView test</h2><div id="log"></div><script type="module" src="./engine.js"></script>',
            encoding='utf-8')
        shutil.copyfile(ROOT / "smoke.js", content / "engine.js")
        (content / "test.glb").write_bytes(b"test" * 4096)
        (content / "路径测试.txt").write_text("风见町", encoding="utf-8")
    else:
        scene = ROOT.parent / "icon.png"
        content = GAME
        if not (content / "index.html").is_file():
            raise RuntimeError("Missing game/index.html")
        if not scene.is_file() or scene.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
            raise RuntimeError("Missing icon.png or invalid PNG signature")
        shutil.copyfile(scene, icon / "scene.png")
    files = {}
    if not smoke:
        for document in ("LICENSE", "NOTICE.md"):
            files["assets/" + document] = ROOT.parent / document
    for file in sorted(content.rglob("*")):
        name = file.relative_to(content)
        if file.is_symlink() or content.resolve() not in file.resolve().parents:
            raise RuntimeError(f"Refusing to follow external content: {name}")
        if not file.is_file() or any(p.startswith(".") for p in name.parts):
            continue
        if any(p in ("node_modules", "__pycache__") for p in name.parts):
            continue
        if file.suffix.lower() in (".p12", ".key", ".keystore", ".jks", ".pem", ".dpapi", ".apk"):
            raise RuntimeError(f"Unexpected private or build file: {name}")
        files["assets/game/" + name.as_posix()] = file
    print(f"Linking {len(files)} assets ({sum(f.stat().st_size for f in files.values()) / 1048576:.2f} MiB)")
    run(work, BUILD / "aapt2.exe", "compile", "--dir", "res", "-o", "res.zip")
    run(work, BUILD / "aapt2.exe", "link", "-I", PLATFORM,
        "--manifest", "AndroidManifest.xml", "-o", "base.apk", "res.zip")
    (work / "classes").mkdir()
    (work / "dex").mkdir()
    sources = [p.relative_to(work) for p in (work / "src").rglob("*.java")]
    run(work, JDK / "bin" / "javac.exe", "-J-Duser.language=en", "--release", "8",
        "-encoding", "UTF-8", "-classpath", PLATFORM, "-d", "classes", *sources)
    classes = [p.relative_to(work) for p in (work / "classes").rglob("*.class")]
    run(work, JAVA, "-Dfile.encoding=UTF-8", "-cp", BUILD / "lib" / "d8.jar",
        "com.android.tools.r8.D8", "--release", "--lib", PLATFORM, "--min-api", "26",
        "--output", "dex", *classes)
    # A newly linked APK can still be held by a Windows file scanner.
    # Retry opening the archive only, never appending the same entry twice.
    for attempt in range(7):
        try:
            archive = zipfile.ZipFile(work / "base.apk", "a", compression=zipfile.ZIP_STORED)
            break
        except PermissionError:
            if attempt == 6:
                raise
            time.sleep(.12 * 2 ** attempt)
    with archive as apk:
        apk.write(work / "dex" / "classes.dex", "classes.dex")
        for name, file in files.items():
            apk.write(file, name)
    align = BUILD / "zipalign.exe"
    run(work, align, "-f", "4", "base.apk", "aligned.apk")
    ks, secret = signer(work)
    tool = [JAVA, "-Dfile.encoding=UTF-8", "-jar", BUILD / "lib" / "apksigner.jar"]
    run(work, *tool, "sign", "--ks", ks, "--ks-type", "PKCS12", "--ks-key-alias", KEY,
        "--ks-pass", "env:" + SECRET, "--key-pass", "env:" + SECRET,
        "--v1-signing-enabled", "false", "--v2-signing-enabled", "true",
        "--v3-signing-enabled", "true", "--v4-signing-enabled", "false",
        "--out", "signed.apk", "aligned.apk", env={**os.environ, SECRET: secret})
    log = run(work, *tool, "verify", "--verbose", "--print-certs", "signed.apk")
    log += run(work, BUILD / "aapt.exe", "dump", "badging", "signed.apk")
    run(work, align, "-c", "4", "signed.apk")
    apk_path = work / "signed.apk"
    with zipfile.ZipFile(apk_path) as apk:
        if apk.testzip() is not None:
            raise RuntimeError("CRC error")
        if any(name.endswith((".jks", ".dpapi", ".p12", ".keystore")) for name in apk.namelist()):
            raise RuntimeError("Signing material must not be packaged")
        for name, source in files.items():
            if apk.getinfo(name).compress_type != zipfile.ZIP_STORED or apk.read(name) != source.read_bytes():
                raise RuntimeError(f"Non-identical or compressed asset: {name}")
    permissions = re.findall(r"uses-permission[^:]*: name='([^']+)'", log)
    if "package: name='" + APP + "'" not in log or permissions != ["android.permission.INTERNET"]:
        raise RuntimeError("Unexpected package or manifest permissions")
    log += f"ZIP verification passed. {len(files)} uncompressed assets matched the source files.\n"
    log += "SHA-256 " + hashlib.sha256(apk_path.read_bytes()).hexdigest() + "\n"
    apk_file = OUT / "smoke.apk" if smoke else ROOT.parent / "风见町.apk"
    report = OUT / ("smoke-verification.txt" if smoke else "verification.txt")
    shutil.copyfile(apk_path, apk_file.with_suffix(".apk.partial"))
    os.replace(apk_file.with_suffix(".apk.partial"), apk_file)
    report.write_text(log, encoding="utf-8")
    for line in log.splitlines():
        if line.startswith(("Verified using v2", "Verified using v3 ", "package:", "sdkVersion:",
                            "targetSdkVersion:", "application-label:", "launchable-activity:", "ZIP ", "SHA-256")):
            print(line)
    print(f"{apk_file}  ({apk_file.stat().st_size / 1048576:.2f} MiB)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true", help="Build a tiny test app in android/build/ only.")
    opts = parser.parse_args()
    for dependency in (JAVA, PLATFORM, BUILD / "aapt2.exe"):
        if not dependency.is_file():
            sys.exit(f"Missing {dependency}. Set KAZEMI_SDK and KAZEMI_JDK.")
    TMP.mkdir(exist_ok=True, parents=True)
    OUT.mkdir(exist_ok=True)
    scratch = Path(tempfile.mkdtemp(prefix="kazemi-", dir=TMP)).resolve()
    try:
        assemble(scratch, opts.smoke)
    finally:
        # Windows can keep a just-scanned APK pending deletion after the last file
        # handle closes. Retry only the exact, private working tree of this run.
        for delay in (0, .15, .3, .6, 1.2, 2.4):
            time.sleep(delay)
            if not scratch.exists():
                break
            if scratch.resolve().parent != TMP.resolve() or not scratch.name.startswith("kazemi-"):
                raise RuntimeError("Unexpected build directory")
            try:
                shutil.rmtree(scratch)
                break
            except OSError as error:
                cleanup_error = error
        else:
            print(f"Temporary files still locked at {scratch}: {cleanup_error}", file=sys.stderr)

