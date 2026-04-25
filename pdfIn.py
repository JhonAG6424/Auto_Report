import streamlit as st
from fpdf import FPDF
import datetime

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="SG Automotriz - Generador de Reportes", layout="centered")

# --- CLASE PDF PERSONALIZADA ---
class ServiceOrderPDF(FPDF):
    def header(self):
        # Logo (Si tienes un archivo 'logo.png', descomenta la línea de abajo)
        # self.image('logo.png', 10, 8, 33)
        
        # Título y Datos de Cabecera
        self.set_font('Arial', 'B', 15)
        self.cell(0, 5, 'ORDEN DE SERVICIO', ln=True, align='C')
        self.set_font('Arial', '', 10)
        self.cell(0, 5, 'S G Automotriz', ln=True, align='C')
        self.cell(0, 5, 'Ubicación: CR 1 # 30-58', ln=True, align='C')
        self.cell(0, 5, 'Email: andrefuker@gmail.com', ln=True, align='C')
        self.ln(10)
        self.line(10, 35, 200, 35) # Línea divisoria

# --- FUNCIÓN GENERADORA DE PDF ---
def generate_pdf(info, motivos, evidencia_gen):
    pdf = ServiceOrderPDF()
    pdf.add_page()
    
    # 1. Información de la Orden
    pdf.ln(5)
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, 'INFORMACIÓN DE LA ORDEN', ln=True)
    
    pdf.set_font('Arial', '', 11)
    pdf.multi_cell(0, 7, (
        f"Orden #: {info['orden']}\n"
        f"Cliente: {info['cliente']}\n"
        f"Vehículo: {info['vehiculo']}\n"
        f"Fecha/Hora Ingreso: {info['fecha']}\n"
        f"Kilometraje: {info['km']}"
    ))
    pdf.ln(5)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())

    # 2. Motivos de Ingreso
    pdf.ln(5)
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, 'MOTIVOS DE INGRESO', ln=True)
    
    for m in motivos:
        pdf.set_font('Arial', 'B', 11)
        pdf.cell(0, 8, f"Motivo {m['num']}:", ln=True)
        pdf.set_font('Arial', '', 11)
        pdf.multi_cell(0, 6, m['desc'])
        
        # Fotos por motivo
        if m['fotos']:
            pdf.ln(2)
            x_pos = 10
            for foto in m['fotos']:
                # FPDF2 acepta objetos de Streamlit directamente
                pdf.image(foto, x=x_pos, y=pdf.get_y(), w=40)
                x_pos += 45
                if x_pos > 160: # Salto si hay más de 4 fotos
                    x_pos = 10
                    pdf.ln(45)
            pdf.ln(45)

    # 3. Evidencia de Ingreso (Página Nueva)
    if evidencia_gen:
        pdf.add_page()
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, 'EVIDENCIA DE INGRESO (FOTOS GENERALES)', ln=True)
        
        col = 0
        x_start = 10
        y_pos = pdf.get_y()
        
        for img in evidencia_gen:
            pdf.image(img, x=x_start + (col * 65), y=y_pos, w=60)
            col += 1
            if col == 3: # Cuadrícula de 3 columnas
                col = 0
                y_pos += 50
                pdf.ln(50)
                # Verificar si necesitamos página nueva para más fotos
                if y_pos > 240:
                    pdf.add_page()
                    y_pos = 20

    # RETORNO CRÍTICO: Convertir bytearray a bytes para Streamlit
    return bytes(pdf.output())

# --- INTERFAZ DE USUARIO (STREAMLIT) ---
st.title("🚗 SG Automotriz")
st.markdown("### Generador de Reportes de Servicio")

# Datos Básicos - Eliminamos 'border=True' para evitar errores de versión
with st.container():
    st.write("---") # Una línea divisoria como alternativa visual al borde
    col1, col2 = st.columns(2)
    with col1:
        orden_n = st.text_input("Número de Orden", placeholder="Ej: 2026-001")
        cliente_n = st.text_input("Nombre del Cliente")
    with col2:
        vehiculo_n = st.text_input("Vehículo (Placa/Modelo)")
        km_n = st.text_input("Kilometraje")
    fecha_n = st.text_input("Fecha y Hora", value=datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))
    st.write("---")

# Gestión de Motivos
st.divider()
st.subheader("📋 Motivos de Ingreso")

if 'motivos' not in st.session_state:
    st.session_state.motivos = []

def agregar_motivo():
    idx = len(st.session_state.motivos) + 1
    st.session_state.motivos.append({"num": idx, "desc": "", "fotos": []})

if st.button("➕ Agregar Nuevo Motivo"):
    agregar_motivo()

# Mostrar motivos agregados
for i, m in enumerate(st.session_state.motivos):
    with st.expander(f"Motivo {m['num']}", expanded=True):
        st.session_state.motivos[i]['desc'] = st.text_area("Descripción", key=f"txt_{i}")
        st.session_state.motivos[i]['fotos'] = st.file_uploader("Fotos del motivo", accept_multiple_files=True, key=f"img_{i}")
        if st.button("Eliminar Motivo", key=f"del_{i}"):
            st.session_state.motivos.pop(i)
            st.rerun()

# Evidencia General
st.divider()
st.subheader("📸 Evidencia de Ingreso")
evidencia_general = st.file_uploader("Cargar fotos generales del vehículo", accept_multiple_files=True)

# Botón Generador
st.write("---")
if st.button("🛠️ GENERAR REPORTE", use_container_width=True):
    if not orden_n or not cliente_n:
        st.warning("⚠️ Completa el número de orden y nombre del cliente.")
    else:
        with st.spinner("Creando PDF..."):
            datos = {
                "orden": orden_n,
                "cliente": cliente_n,
                "vehiculo": vehiculo_n,
                "km": km_n,
                "fecha": fecha_n
            }
            
            try:
                archivo_pdf = generate_pdf(datos, st.session_state.motivos, evidencia_general)
                
                st.success("✅ ¡Reporte generado con éxito!")
                st.download_button(
                    label="⬇️ Descargar Reporte PDF",
                    data=archivo_pdf,
                    file_name=f"Orden_{orden_n}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
            except Exception as e:
                st.error(f"Hubo un error al generar el PDF: {e}")