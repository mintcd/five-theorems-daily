// PreTeXt indexes names joined by an en dash as separate words in its prose.
// Split the corresponding query tokens without changing what the reader typed.
(() => {
  function splitNames(token) {
    const term = token.toString();
    if (!/[-‐‑–—]/.test(term)) return token;
    return term.split(/[-‐‑–—]+/).filter(Boolean).map(word => token.clone(() => word));
  }
  lunr.Pipeline.registerFunction(splitNames, 'ftd-split-names');
  ptx_lunr_idx.pipeline.before(lunr.stemmer, splitNames);
})();
