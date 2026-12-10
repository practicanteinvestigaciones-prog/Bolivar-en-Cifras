"""
Dimensiones de Inflación: texto e ID tal como están hoy en el tablero (CSV_Indicadores_ORIGINAL/Inflación,
copiados el 6-oct-2026). Regla 5: estos IDs NO se reordenan.

Solo quedan las dimensiones PROPIAS del tema (cultivo, artículo, especie, división). Año, mes,
municipio, departamento y ciudad ya no tienen tabla aquí: son dim_tiempo, dim_mes y dim_territorio
(ver dimensiones.py). inflacion.py agrega al final, con el siguiente ID,
cualquier valor nuevo que aparezca en la fuente, y lo avisa en pantalla.

Cada entrada es: NOMBRE = (columna_texto, columna_id, [(texto, id), ...])
"""

CULTIVOS_ASEM = ('Cultivo', 'Id_Cultivo', [
    ('Otras hortalizas', 1), ('Plantas aromáticas', 2), ('Ahuyama', 3), ('Ají', 4), ('Ajonjolí', 5),
    ('Batata', 6), ('Ciruela', 7), ('Frijol', 8), ('Guandul', 9), ('Guayaba', 10), ('Limón', 11),
    ('Maíz', 12), ('Mamoncillo', 13), ('Mango', 14), ('Melón', 15), ('Níspero', 16), ('Ñame', 17),
    ('Patilla', 18), ('Plátano', 19), ('Sorgo', 20), ('Tamarindo', 21), ('Yuca', 22), ('Millo', 23),
    ('Naranja', 24), ('Palma de aceite', 25), ('Papaya', 26), ('Coco', 27), ('Banano', 28),
    ('Otras raíces y tubérculos', 29), ('Pomelo', 30), ('Berenjena', 31), ('Cebolla de rama', 32),
    ('Col', 33), ('Maracuyá', 34), ('Sábila', 35), ('Anón', 36), ('Habichuela', 37), ('Marañón', 38),
    ('Tomate', 39), ('Algodón', 40), ('Arroz', 41), ('Calabacín, calabaza', 42), ('Cilantro', 43),
    ('Guanábana', 44), ('Jengibre', 45), ('Aguacate', 46), ('Cacao', 47), ('Corozo', 48), ('Caña', 49),
    ('Cebolla de bulbo', 50), ('Otros cultivos para condimentos, bebidas medicinales y aromáticas', 51),
    ('Pepino Cohombro', 52), ('Pimentón', 53), ('Zapote', 54), ('Piña', 55), ('Sacha inchi', 56),
    ('Tabaco', 57), ('Mandarina', 58), ('Otros cítricos', 59), ('Café', 60), ('Achiote', 61),
    ('Pitahaya', 62), ('Lulo', 63), ('Malanga, achín, yota, papa china, bore', 64), ('Fique', 65),
    ('Mora', 66), ('Tomate de árbol', 67), ('Lechuga', 68), ('Repollo', 69), ('Zanahoria', 70),
    ('Curuba', 71), ('Ruda', 72), ('Tangelo', 73), ('Otros frutales', 74), ('Soya', 75), ('Lima', 76),
    ('Otros cultivos tropicales tradicionales', 77), ('Arracacha', 78), ('Guama', 79), ('Orégano', 80),
    ('Toronja', 81), ('Toronjil', 82),
])

ARTICULOS_PPROM = ('ARTICULO', 'Id_Articulo', [
    ('Aceite girasol', 1), ('Aceite vegetal mezcla', 2), ('Aguacate papelillo', 3), ('Ahuyama', 4),
    ('Ají topito dulce', 5), ('Ajo importado', 6), ('Alas de pollo con costillar', 7), ('Apio', 8),
    ('Arroz de primera', 9), ('Arroz de segunda', 10), ('Arroz excelso', 11),
    ('Arveja verde seca importada', 12), ('Avena en hojuelas', 13), ('Azúcar refinada', 14),
    ('Azúcar sulfitada', 15), ('Basa, entero congelado importado', 16),
    ('Bocachico importado congelado', 17), ('Café instantáneo', 18), ('Café molido', 19),
    ('Carne de cerdo, brazo con hueso', 20), ('Carne de cerdo, brazo sin hueso', 21),
    ('Carne de cerdo, costilla', 22), ('Carne de cerdo, lomo con hueso', 23),
    ('Carne de cerdo, lomo sin hueso', 24), ('Carne de cerdo, pernil con hueso', 25),
    ('Carne de cerdo, pernil sin hueso', 26), ('Carne de res, bola de brazo', 27),
    ('Carne de res, bola de pierna', 28), ('Carne de res, bota', 29), ('Carne de res, cadera', 30),
    ('Carne de res, centro de pierna', 31), ('Carne de res, chatas', 32), ('Carne de res, costilla', 33),
    ('Carne de res, falda', 34), ('Carne de res, lomo fino', 35), ('Carne de res, muchacho', 36),
    ('Carne de res, punta de anca', 37), ('Carne de res, sobrebarriga', 38), ('Cebolla cabezona blanca', 39),
    ('Cebolla cabezona roja peruana', 40), ('Cebolla junca Berlín', 41), ('Chocolate dulce', 42),
    ('Chócolo mazorca', 43), ('Cilantro', 44), ('Coco', 45), ('Fécula de maíz', 46),
    ('Fríjol cabeza negra importado', 47), ('Fríjol palomito importado', 48), ('Fríjol Zaragoza', 49),
    ('Galletas dulces redondas con crema', 50), ('Galletas saladas', 51), ('Gelatina', 52),
    ('Guayaba pera', 53), ('Habichuela', 54), ('Harina de trigo', 55), ('Harina precocida de maíz', 56),
    ('Huevo rojo A', 57), ('Jugo de frutas', 58), ('Jugo instantáneo (sobre)', 59), ('Leche en polvo', 60),
    ('Lechuga Batavia', 61), ('Lenteja importada', 62), ('Limón común', 63), ('Limón Tahití', 64),
    ('Lulo', 65), ('Maíz amarillo trillado', 66), ('Maíz blanco trillado', 67), ('Mandarina común', 68),
    ('Manzana roja importada', 69), ('Manzana verde importada', 70), ('Maracuyá valluno', 71),
    ('Mayonesa doy pack', 72), ('Mora de Castilla', 73), ('Naranja común', 74), ('Ñame espino', 75),
    ('Panela cuadrada blanca', 76), ('Papa criolla limpia', 77), ('Papa única', 78), ('Papaya tainung', 79),
    ('Pastas alimenticias', 80), ('Patilla', 81), ('Pechuga de pollo', 82), ('Pera importada', 83),
    ('Pierna pernil con rabadilla', 84), ('Pimentón', 85), ('Plátano hartón verde', 86),
    ('Pollo entero congelado sin vísceras', 87), ('Queso costeño', 88), ('Remolacha', 89),
    ('Repollo blanco', 90), ('Sal yodada', 91), ('Salsa de tomate doy pack', 92), ('Sardinas en lata', 93),
    ('Tilapia roja entera congelada', 94), ('Tomate chonto', 95), ('Tomate de árbol', 96),
    ('Tomate Riogrande bumangués', 97), ('Uva red globe nacional', 98), ('Vinagre', 99),
    ('Yuca criolla', 100), ('Zanahoria bogotana', 101), ('Cebolla cabezona roja', 102),
    ('Mojarra lora entera congelada', 103), ('Naranja Valencia', 104), ('Pepino cohombro', 105),
    ('Huevo rojo AA', 106), ('Aguacate común', 107), ('Brócoli', 108), ('Coliflor', 109), ('Espinaca', 110),
    ('Fríjol cabeza negra nacional', 111), ('Guayaba común', 112), ('Mango Tommy', 113),
    ('Rábano rojo', 114), ('Ñame diamante', 115), ('Piña gold', 116),
    ('Cebolla cabezona roja importada', 117), ('Sierra entera congelada', 118),
    ('Mojarra lora entera fresca', 119), ('Tilapia roja entera fresca', 120), ('Panela redonda blanca', 121),
    ('Papa rubí', 122), ('Piña perolera', 123),
])

ESPECIES_PEC = ('Especie', 'Id_especie', [
    ('Porcino', 1), ('Búfalo', 2), ('Caprinos', 3), ('Equinos', 4), ('Ovinos', 5), ('Aves', 6),
    ('Bovino', 7),
])

DIVISIONES_IPC = ('División_name', 'Id_division', [
    ('Alojamiento, Agua, Electricidad, Gas Y Otros Combustibles', 1), ('Prendas De Vestir Y Calzado', 2),
    ('Alimentos y bebidas no alcohólicas', 3), ('Restaurantes Y Hoteles', 4),
    ('Bienes Y Servicios Diversos', 5), ('Recreación Y Cultura', 6), ('Información Y Comunicación', 7),
    ('Bebidas alcohólicas y tabaco', 8), ('Salud', 9),
    ('Muebles, artículos para el hogar y para la conservación ordinaria del', 10), ('Educación', 11),
    ('Transporte', 12),
])
