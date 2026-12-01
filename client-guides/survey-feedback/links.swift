import PDFKit
let doc = PDFDocument(url: URL(fileURLWithPath: CommandLine.arguments[1]))!
var internalLinks = 0, external = 0, sample: [String] = []
for i in 0..<doc.pageCount { for a in doc.page(at: i)!.annotations where a.type == "Link" {
  if let d = a.destination, let pg = d.page { internalLinks += 1; if sample.count < 6 { sample.append("p\(i+1)->p\(doc.index(for: pg)+1)") } }
  else if a.url != nil { external += 1 } } }
print("pages:", doc.pageCount, "internal links:", internalLinks, "url links:", external, sample)
