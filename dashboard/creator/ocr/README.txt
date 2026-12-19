Screenshot reader for the Creator's Post analysis (v108, 19 Dec 2026)

Press Ctrl+V on Post analysis with a screenshot of a post's insights (YouTube Studio or Instagram) and the numbers are read
here, in your browser: nothing is uploaded anywhere. The Creator then shows them in a form to check before adding the post.

Files (keep them together in this folder):
- tesseract.min.js, worker.min.js        Tesseract.js 5.1.1 (Apache License 2.0, https://github.com/naptha/tesseract.js)
- tesseract-core-simd-lstm.wasm.js       the reader itself, for browsers with SIMD (all current ones)
- tesseract-core-lstm.wasm.js            the same, for older browsers
- eng.traineddata.gz                     English text model (tessdata 4.0.0 best_int)

The first screenshot takes a few seconds while these load; after that they come from the browser's cache.
