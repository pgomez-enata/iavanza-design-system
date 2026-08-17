import Foundation
import Vision
import CoreImage

// uso: cara imagen.png   → imprime JSON con la caja de la cara en píxeles (origen arriba-izq)
//
// El perfil de anchos de la silueta no sirve para encontrar la barbilla cuando la cabeza
// va ladeada o el pelo sobresale: el primer estrechamiento cae en la nariz. Vision sí la
// encuentra, y su caja de cara tiene el borde inferior justo en el mentón.

let args = CommandLine.arguments
guard args.count >= 2 else {
    FileHandle.standardError.write("uso: cara imagen.png\n".data(using: .utf8)!)
    exit(1)
}
guard let src = CIImage(contentsOf: URL(fileURLWithPath: args[1])) else {
    FileHandle.standardError.write("no se pudo leer la imagen\n".data(using: .utf8)!)
    exit(1)
}
let W = src.extent.width, H = src.extent.height

let handler = VNImageRequestHandler(ciImage: src, options: [:])
let req = VNDetectFaceRectanglesRequest()
do { try handler.perform([req]) } catch {
    FileHandle.standardError.write("fallo Vision: \(error)\n".data(using: .utf8)!)
    exit(1)
}
guard let caras = req.results, !caras.isEmpty else {
    print("{\"caras\": 0}")
    exit(0)
}
// Vision normaliza con el origen ABAJO a la izquierda; aquí se pasa a píxeles arriba-izq.
func caja(_ b: CGRect) -> String {
    let x = b.origin.x * W, ancho = b.width * W, alto = b.height * H
    let y = (1 - b.origin.y - b.height) * H
    return "{\"x\": \(Int(x)), \"y\": \(Int(y)), \"ancho\": \(Int(ancho)), \"alto\": \(Int(alto))}"
}
// La cara más grande es la del ponente; las del fondo son pequeñas. Se sigue publicando
// suelta —hay código que sólo quiere la barbilla del ponente— y además van TODAS en «todas»,
// que es lo que hace falta para no poner texto encima de ninguna cara.
let c = caras.max(by: { $0.boundingBox.width * $0.boundingBox.height
                      < $1.boundingBox.width * $1.boundingBox.height })!
let b = c.boundingBox
let x = b.origin.x * W
let ancho = b.width * W
let alto = b.height * H
let y = (1 - b.origin.y - b.height) * H
let todas = caras.map { caja($0.boundingBox) }.joined(separator: ", ")
print("""
{"caras": \(caras.count), "x": \(Int(x)), "y": \(Int(y)), \
"ancho": \(Int(ancho)), "alto": \(Int(alto)), "barbilla": \(Int(y + alto)), \
"todas": [\(todas)]}
""")
