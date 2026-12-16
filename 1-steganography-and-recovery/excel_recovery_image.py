import openpyxl
import numpy as np
from skimage.color import lab2rgb
from PIL import Image

wb = openpyxl.load_workbook('ESP32_ADXL345_3Axis_Telemetry.xlsx', data_only=True)

def sheet_to_array(ws):
    data = []
    for row in ws.iter_rows(values_only=True):
        data.append([float(v) if v is not None else 0.0 for v in row])
    return np.array(data)

L = sheet_to_array(wb['Sheet1'])
a = sheet_to_array(wb['Sheet2'])
b = sheet_to_array(wb['Sheet3'])

lab_image = np.stack([L, a, b], axis=-1)
rgb_image = lab2rgb(lab_image)
rgb_uint8 = np.clip(rgb_image * 255, 0, 255).round().astype(np.uint8)

Image.fromarray(rgb_uint8).save('imagem_reconstruida.png')
print("Guardado em imagem_reconstruida.png")
print("Dimensões finais:", rgb_uint8.shape)
