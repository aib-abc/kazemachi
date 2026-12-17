// Included only in the temporary package made with --smoke.
const log = message => {
  const row = document.createElement("div");
  row.textContent = message;
  document.querySelector("#log").appendChild(row);
};
for (const event of ["pause", "resume", "insets", "back"]) {
  window.addEventListener("kaze:" + event, () => log("kaze:" + event));
}
(async () => {
  const gl = document.createElement("canvas").getContext("webgl2");
  log("WebGL 2: " + !!gl + (gl ? " / " + gl.getParameter(gl.MAX_TEXTURE_SIZE) : ""));
  const model = await fetch("test.glb");
  log("GLB: " + model.status + " / " + (await model.arrayBuffer()).byteLength + " bytes");
  for (const [range, length, prefix] of [
    ["bytes=0-7", 8, "test"],
    ["bytes=11-20", 10, "ttes"],
    ["bytes=11-", 16373, "ttes"]
  ]) {
    try {
      const part = await fetch("test.glb", { headers: { Range: range } });
      const buffer = await part.arrayBuffer();
      const ok = part.status === 206 && buffer.byteLength === length
        && new TextDecoder().decode(buffer.slice(0, 4)) === prefix;
      log(range + " " + part.status + "/" + buffer.byteLength + (ok ? " OK" : " FAILED"));
    } catch (e) { log(range + " " + e); }
  }
  const encoded = await fetch("路径测试.txt");
  log("UTF8: " + encoded.status + " / " + (await encoded.text() === "风见町"));
  localStorage.setItem("smoke", "1");
  log("Local storage: " + (localStorage.getItem("smoke") === "1"));
  log("UA: " + navigator.userAgent);
})().catch(error => log(String(error)));

