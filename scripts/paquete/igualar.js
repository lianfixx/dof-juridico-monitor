// Igualar el Word con el PDF (01/12/2026, a petición de Emi: «quiero que sea el mismo estilo de pdf»).
//
// La librería docx escribe el interlineado (`w:line`) sin `w:lineRule`. LibreOffice, que arma el PDF,
// lo toma como interlineado exacto (252 = 12.6 pt) y Word y Google Docs como múltiplo (252 = 1.05
// líneas), así que el Word salía más apretado que el PDF y con otro número de páginas. Aquí cada
// `w:line` se convierte en el múltiplo que da, en Word, Google Docs y LibreOffice, la misma distancia
// que tenía el PDF:  múltiplo = (line / 20) / (1.149 × tamaño de letra mayor del párrafo).
//
// También el número de página: sin resultado previo, LibreOffice lo dibujaba con la letra por defecto
// (más grande y con serifas). Se parte en corridas con el formato del pie y un resultado inicial.
//
// Uso como programa, para corregir un Word ya generado:  node igualar.js entrada.docx salida.docx
const path = require("path");

const ALTO_ARIAL = 1.149; // alto de una línea sencilla de Arial, en múltiplos del tamaño de letra

function igualarInterlineado(xml) {
  return xml.replace(/<w:p(?=[ >])[\s\S]*?<\/w:p>/g, (par) => {
    const m = par.match(/<w:spacing\b[^>]*\bw:line="(\d+)"[^>]*\/>/);
    if (!m || /w:lineRule=/.test(m[0])) return par;
    const tallas = [...par.matchAll(/<w:sz w:val="(\d+)"\/>/g)].map((x) => Number(x[1]) / 2);
    const pt = tallas.length ? Math.max(...tallas) : 9.5;
    const auto = Math.round((240 * Number(m[1]) / 20) / (ALTO_ARIAL * pt));
    return par.replace(m[0], m[0].replace(/w:line="\d+"/, `w:line="${auto}" w:lineRule="auto"`));
  });
}

function igualarNumeroDePagina(xml) {
  return xml.replace(
    /<w:r>(<w:rPr>(?:(?!<\/w:rPr>)[\s\S])*<\/w:rPr>)<w:fldChar w:fldCharType="begin"\/><w:instrText xml:space="preserve">PAGE<\/w:instrText><w:fldChar w:fldCharType="separate"\/><w:fldChar w:fldCharType="end"\/><\/w:r>/g,
    (_, rpr) => [
      '<w:fldChar w:fldCharType="begin"/>', '<w:instrText xml:space="preserve"> PAGE </w:instrText>',
      '<w:fldChar w:fldCharType="separate"/>', "<w:t>1</w:t>", '<w:fldChar w:fldCharType="end"/>',
    ].map((x) => `<w:r>${rpr}${x}</w:r>`).join(""));
}

function cargarJSZip() {
  try { return require("jszip"); } catch (e) {
    return require(require.resolve("jszip", { paths: [path.dirname(require.resolve("docx"))] })); // viene con docx
  }
}

async function igualarDocx(buffer) {
  const zip = await cargarJSZip().loadAsync(buffer);
  for (const nombre of Object.keys(zip.files).filter((n) => /^word\/(document|footer\d*|header\d*)\.xml$/.test(n))) {
    zip.file(nombre, igualarNumeroDePagina(igualarInterlineado(await zip.file(nombre).async("string"))));
  }
  return zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" });
}

module.exports = { igualarDocx, igualarInterlineado, igualarNumeroDePagina };

if (require.main === module) {
  const fs = require("fs");
  const [entrada, salida] = process.argv.slice(2);
  if (!entrada || !salida) { console.error("Uso: node igualar.js entrada.docx salida.docx"); process.exit(2); }
  igualarDocx(fs.readFileSync(entrada)).then((b) => { fs.writeFileSync(salida, b); console.log("ok"); });
}
