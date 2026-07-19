from pathlib import Path
import numpy as np
import pandas as pd
from sqlalchemy import create_engine


BASE_DIR = Path(__file__).resolve().parent

#Función que optimiza las base de datos
def optimizar_memoria(df): 
    '''Optimiza el uso de memoria del DataFrame'''
    for col in df.columns: 
        #Cambio de object a category
        if df[col].dtype == 'object': 
            unico_ratio = df[col].nunique(dropna=False) / max(len(df[col]), 1)
            if unico_ratio <= 0.5:
                df[col] = df[col].astype('category')
        #Cambio de int64 a integer
        elif df[col].dtype == 'int64': 
            df[col] = pd.to_numeric(df[col], downcast='integer')
        #Cambio de float64 a float
        elif df[col].dtype == 'float64': 
            df[col] = pd.to_numeric(df[col], downcast='float')
    return df


def mapear_columna(df, columna, mapeo, valor_por_defecto=np.nan):
    if columna not in df.columns:
        return df
    serie = df[columna].astype('string').str.strip()
    df[columna] = serie.map(mapeo).fillna(valor_por_defecto)
    return df


def generar_id_cons(serie, recortar=0):
    serie = serie.astype('string').str.strip().str.replace(r'\.0$', '', regex=True)
    if recortar > 0:
        serie = serie.str[:-recortar].where(serie.str.len() > recortar, serie)
    return serie

#Limpieza de datos de base personas
def limpiar_personas(df): 
    '''Limpieza y transformación de la base Personas'''
    df = df.rename(columns={
        #Variable demografícas
        'p03': 'Edad', 
        'p02': 'Sexo',
        'p06': 'Estado_civil',
        'p15': 'Etnia',
         #Educación: 
        'nnivins': 'Nivel_Instrucción',
         #Mercado Laboral
        'p20': 'Trabajó_Semana_pasada',
        'p24': 'Horas_Semanas_pasada',
        'p42': 'Categoría_ocupación',    
        #Variable central
        'ingrl': 'Ingresos'
    })
    
    #Mapeo de categorías
    mapear_columna(df, 'area', {'1': 'Urbana', '2': 'Rural'})
    mapear_columna(df, 'Sexo', {'1': 'Hombre', '2': 'Mujer'})
    mapear_columna(df, 'Estado_civil', {'1': 'Casado(a)', '2': 'Separado(a)', '3': 'Divorciado(a)', '4': 'Viudo(a)', '5': 'Unión libre', '6': 'Soltero(a)'})
    mapear_columna(df, 'Etnia', {'1': 'Indígena', '2': 'Afroecuatoriano', '3': 'Negro', '4': 'Mulato', '5': 'Montuvio', '6': 'Mestizo', '7': 'Blanco', '8': 'Otra'})
    mapear_columna(df, 'Nivel_Instrucción', {'1': 'Ninguno', '2': 'Centro de Alfabetización', '3': 'Educación Básica', '4': 'Educación Media/Bachillerato', '5': 'Superior'})
    mapear_columna(df, 'Categoría_ocupación', {'1': 'Empleado de gobierno', '2': 'Empleado privado', '3': 'Empleado tercerizado', '4': 'Jornalero o peón', '5': 'Patrono', '6': 'Cuenta Propia', '7': 'Trabajador del hogar no remunerado', '8': 'Trabajador no del hogar no remunerado', '9': 'Ayudante no remunerado de asalariado/jornalero', '10': 'Empleado(a) Doméstico(a)'})
    mapear_columna(df, 'condact', {'0': 'Menores de 15 años', '1': 'Empleo Adecuado/Pleno', '2': 'Subempleo por insuficiencia de tiempo de trabajo', '3': 'Subempleo por insuficiencia de ingresos', '4': 'Otro empleo no pleno', '5': 'Empleo no remunerado', '6': 'Empleo no clasificado', '7': 'Desempleo abierto', '8': 'Desempleo oculto', '9': 'Población Económicamente Inactiva'})

    #Variable númericas
    #Horas trabajadas la semana pasada
    df['Horas_Semanas_pasada'] = pd.to_numeric(df['Horas_Semanas_pasada'], errors='coerce')
    #Ingresos laborales
    df['Ingresos'] = pd.to_numeric(df['Ingresos'], errors='coerce')
    df['Ingresos'] = df['Ingresos'].replace([999999, '999999', ' ',-1], np.nan)

    #Identificador de hogar
    #Se eliminaran los dos ultimos números para poder aplicar JOIN con la base consumidor. 
    if 'id_hogar' in df.columns:
        df['id_hogar_cons'] = generar_id_cons(df['id_hogar'], recortar=2)
        
    return df

#Limpieza de datos de base viviendas
def limpiar_viviendas(df): 
    '''Limpieza y transformación de la base Viviendas'''
    df = df.rename(columns = {
        #Calidad de vivienda
        'vi02': 'Tipo_vivienda',
        'vi03a':'Material_techo',
        'vi04a':'Material_piso',
        'vi05a':'Material_paredes',
        # Infraestructura
        'vi09': 'Servicio_higiénico',
        'vi10': 'Agua',
        'vi12':'Alumbrado',
        'vi13':'Basura',
        #Activos
        'vi1511':'Vehículo',
        'vi1512':'Moto',
        #Propietario vivienda
        'vi14':'Tenencia',
        'vi141':'Valor_arriendo'
    })
    
    #Mapeo de  categorías
    mapear_columna(df, 'Tipo_vivienda', {'1': 'Casa o villa', '2': 'Departamento', '3': 'Cuartos en casa de inquilinato', '4': 'Mediagua', '5': 'Rancho, covacha', '6': 'Cuenta Propia', '7': 'Choza', '8': 'Otra'})
    mapear_columna(df, 'Material_techo', {'1': 'Hormigón (losa, cemento)', '2': 'Fibrocemento,asbesto (eternit, eurolit)', '3': 'Zinc, Aluminio', '4': 'Teja', '5': 'Palma, paja u hoja', '6': 'Otro Material'})
    mapear_columna(df, 'Material_piso', {'1': 'Duela, parquet, tablón tratado o piso flotante', '2': 'Cerámica, baldosa, vinil o porcelanato', '3': 'Mármol o marmetón', '4': 'Ladrillo o cemento', '5': 'Tabla / tablón no tratado', '6': 'Caña', '7': 'Tierra', '8': 'Otro Material'})
    mapear_columna(df, 'Material_paredes', {'1': 'Hormigón/Ladrillo o Bloque', '2': 'Asbesto/Cemento (Fibrolit)', '3': 'Adobe o Tapia', '4': 'Madera', '5': 'Caña revestida o bahareque', '6': 'Caña no revestida o estera', '7': 'Otra Material'})
    mapear_columna(df, 'Servicio_higiénico', {'1': 'Excusado y alcantarillado', '2': 'Excusado y pozo séptico', '3': 'Excusado y pozo ciego', '4': 'Letrina', '5': 'No tiene'})
    mapear_columna(df, 'Agua', {'1': 'Red pública', '2': 'Pila o llave pública', '3': 'Otra fuente por tubería', '4': 'Carro repartidor, triciclo', '5': 'Pozo', '6': 'Río, vertiente, acequia', '7': 'Otro'})
    mapear_columna(df, 'Alumbrado', {'1': 'Empresa eléctrica pública', '2': 'Planta eléctrica privada', '3': 'Vela, candil, mechero, gas', '4': 'Ninguno'})
    mapear_columna(df, 'Basura', {'1': 'Contratan el servicio', '2': 'Servicio municipal', '3': 'Botan a la calle, quebrada, río', '4': 'La queman, entierran', '5': 'Otra'})
    mapear_columna(df, 'Vehículo', {'1': 'Si', '2': 'No'})
    mapear_columna(df, 'Moto', {'1': 'Si', '2': 'No'})
    mapear_columna(df, 'Tenencia', {'1': 'En arriendo', '2': 'Anticresis y/o arriendo', '3': 'Propia y la está pagando', '4': 'Propia y totalmente pagada', '5': 'Cedida', '6': 'Recibida por servicios', '7': 'Otra'})
    
    #Identificador de hogar
    #Se eliminaran los dos ultimos números para poder aplicar JOIN con la base consumidor. 
    if 'id_hogar' in df.columns:
        df['id_hogar_cons'] = generar_id_cons(df['id_hogar'], recortar=2)

    return df


#Limpieza de datos de base consumidor
def limpiar_consumidor(df): 
    '''Limpieza y transformación de la base consumidor'''
    df = df.rename(columns = {
        #Situación del Hogar
        'c01':'Situación_actual', #Con relación al mes anterior, la situación económica de su hogar es:
        'c02':'Situación_futuro', #Cómo cree usted que será la situación económica de su hogar dentro de los próximos 3 meses:
        #Perspectivas del país
        'c18':'Economía_país_actual',
        'c19':'Economía_país_futuro',
        #Perspectivas mercado laboral
        'c20a':'Busqueda_empleo_actual',
        'c21a':'Busqueda_empleo_futuro', 
    })
    
    #Mapeo 
    situacion_map = {1:'Mejor', 2:'Igual', 3:'Peor'}
    #Cada una de estas variables tiene el mismo mapeo. 
    cols_map = ['Situación_actual', 'Situación_futuro', 'Economía_país_actual', 'Economía_país_futuro', 'Busqueda_empleo_actual', 'Busqueda_empleo_futuro']
    for col in cols_map:
       if col in df.columns: 
            df[col] = df[col].astype('string').str.strip().map({str(k): v for k, v in situacion_map.items()})
            # Manejo de valores no mapeados (NaN)
            df[col] = df[col].fillna('No responde')
    
    #Identificador de hogar
    if 'id_hogar' in df.columns:
        df['id_hogar_cons'] = generar_id_cons(df['id_hogar'], recortar=0)
    return df


#Cargar las base de datos
def cargar_datos(exportar_sql=True):
    
    print('Procesando datos...')
    '''Función principal: cargar, limpia y optimiza todas las bases'''
    #Rutas de carpetas
    carpeta_p = BASE_DIR / 'ENEMDU_PERSONAS_TRIMESTRAL'
    carpeta_v = BASE_DIR / 'ENEMDU_VIVIENDAS_TRIMESTRAL'
    carpeta_c = BASE_DIR / 'ENEMDU_CONSUMIDOR_MENSUAL'  

    for carpeta in (carpeta_p, carpeta_v, carpeta_c):
        if not carpeta.exists():
            raise FileNotFoundError(f'No existe la carpeta requerida: {carpeta}')

    # Cargar datos
    archivos_personas = [str(p) for p in carpeta_p.glob('*.csv')]
    archivos_viviendas = [str(v) for v in carpeta_v.glob('*.csv')]
    archivos_consumidor = [str(c) for c in carpeta_c.glob('*.csv')]

    if not archivos_personas:
        raise FileNotFoundError(f'No se encontraron CSV en: {carpeta_p}')
    if not archivos_viviendas:
        raise FileNotFoundError(f'No se encontraron CSV en: {carpeta_v}')
    if not archivos_consumidor:
        raise FileNotFoundError(f'No se encontraron CSV en: {carpeta_c}')
    
    print(f'⏳Procesando datos...')
    print(f'⚙️Archivos encontrados')
    print(f'⏳ Personas: {len(archivos_personas)}')
    print(f'⏳ Viviendas: {len(archivos_viviendas)}')
    print(f'⏳ Consumidor: {len(archivos_consumidor)}')

    df_base_personas = pd.concat([pd.read_csv(p, sep=';', low_memory=False) for p in archivos_personas], ignore_index=True)
    df_base_viviendas = pd.concat([pd.read_csv(v, sep=';', low_memory=False) for v in archivos_viviendas], ignore_index=True)
    df_base_consumidor = pd.concat([pd.read_csv(c, sep=';', low_memory=False) for c in archivos_consumidor], ignore_index=True)
    
    #Aplicar limpiezas 
    df_base_personas = limpiar_personas(df_base_personas)
    df_base_viviendas = limpiar_viviendas(df_base_viviendas)
    df_base_consumidor = limpiar_consumidor(df_base_consumidor)
    
     
    #Optimización de memoria 
    df_base_personas = optimizar_memoria(df_base_personas)
    df_base_viviendas = optimizar_memoria(df_base_viviendas)
    df_base_consumidor = optimizar_memoria(df_base_consumidor)
    
    #Exportar a sql
    if exportar_sql: 
        engine = create_engine(f'sqlite:///{BASE_DIR / "analisis_ENEMDU_2025_2026.db"}')
        
        tablas_proyecto = {
            'personas': df_base_personas,
            'viviendas':df_base_viviendas,
            'consumidor': df_base_consumidor
        }
        
        for nombre_tabla, df in tablas_proyecto.items(): 
            for col in df.columns: 
                col_lower = col.lower()
                
                if 'id' in col_lower or 'hogar' in col_lower or 'vivienda' in col_lower:
                     df[col] = df[col].astype('string').str.strip()
                
                elif df[col].dtype == 'int64' or df[col].dtype == 'object': 
                    try: 
                        if df[col].max() > 9e15: 
                            df[col] = df[col].astype(str)
                    except (TypeError, ValueError): 
                        pass
                    
            df.to_sql(name=nombre_tabla, con = engine, if_exists='replace', index=False)
            print(f"✅Tabla '{nombre_tabla}' exportada exitosamente con {len(df)} registros.")
  
   
    
    print("✅ ETL completado exitosamente")
    print(f' Personas: {len(df_base_personas):,} registros')
    print(f' Viviendas: {len(df_base_viviendas):,} registros')
    print(f' Consumidor: {len(df_base_consumidor):,} registros')

    return df_base_personas, df_base_viviendas, df_base_consumidor


# Para ejecutar directamente
if __name__ == "__main__":
    df_p, df_v, df_c = cargar_datos()
    
