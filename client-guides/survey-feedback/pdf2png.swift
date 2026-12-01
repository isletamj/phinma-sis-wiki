import PDFKit
import AppKit
let args = CommandLine.arguments
let url = URL(fileURLWithPath: args[1]); let outDir = args[2]
let scale: CGFloat = args.count > 3 ? CGFloat(Double(args[3]) ?? 1.5) : 1.5
guard let doc = PDFDocument(url: url) else { print("cannot open"); exit(1) }
print("pages:", doc.pageCount)
var text = ""
for i in 0..<doc.pageCount {
  guard let page = doc.page(at: i) else { continue }
  let box = page.bounds(for: .mediaBox)
  if i == 0 { print("size pt:", box.width, box.height) }
  let w = Int(box.width*scale), h = Int(box.height*scale)
  let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: w, pixelsHigh: h, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
  NSGraphicsContext.saveGraphicsState()
  let ctx = NSGraphicsContext(bitmapImageRep: rep)!
  NSGraphicsContext.current = ctx
  NSColor.white.setFill(); NSRect(x:0,y:0,width:w,height:h).fill()
  ctx.cgContext.scaleBy(x: scale, y: scale)
  page.draw(with: .mediaBox, to: ctx.cgContext)
  NSGraphicsContext.restoreGraphicsState()
  let png = rep.representation(using: .png, properties: [:])!
  try! png.write(to: URL(fileURLWithPath: String(format: "%@/p%02d.png", outDir, i+1)))
  text += "\n===== PAGE \(i+1) =====\n" + (page.string ?? "")
}
try! text.write(toFile: outDir + "/text.txt", atomically: true, encoding: .utf8)
