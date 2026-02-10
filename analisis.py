from pathlib import Path
from string import Template
import webbrowser

import pandas as pd
import matplotlib.pyplot as plt

column_types = {
	'cantidad': 'int64',
	'precio': 'float64',
}

df = pd.read_csv(
	'ventas.csv',
	parse_dates=['fecha'],
	dtype=column_types,
)

df['mes'] = df['fecha'].dt.to_period('M')
df['ingreso'] = df['cantidad'] * df['precio']

ventas_por_mes = df.groupby('mes', sort=True)['ingreso'].sum()
periodo_inicio = ventas_por_mes.index.min()
periodo_fin = ventas_por_mes.index.max()
total_ingresos = ventas_por_mes.sum()
ventas_por_mes_texto = ventas_por_mes.to_string()

print("Ventas por mes:")

print(ventas_por_mes)

ventas_por_mes_display = ventas_por_mes.copy()
ventas_por_mes_display.index = ventas_por_mes_display.index.astype(str)

ventas_por_producto = df.groupby('producto').agg({
	'cantidad': 'sum',
	'ingreso': 'sum',
})

mas_vendido = ventas_por_producto['cantidad'].idxmax()

mayor_ingreso = ventas_por_producto['ingreso'].idxmax()

print(f"Producto más vendido en unidades: {mas_vendido} (total {ventas_por_producto.loc[mas_vendido, 'cantidad']})")

print(f"Producto con mayores ingresos: {mayor_ingreso} (total {ventas_por_producto.loc[mayor_ingreso, 'ingreso']:.2f} €)")

plt.figure(figsize=(6,4))

ventas_por_mes_display.plot(kind='bar', color='#4a90e2')

plt.title("Ventas por Mes")

plt.xlabel("Mes")

plt.ylabel("Ventas (€)")

plt.tight_layout()

plt.savefig("ventas_por_mes.png")

plt.show()


top5 = ventas_por_producto.nlargest(5, 'ingreso')

top5_texto = top5[['cantidad', 'ingreso']].to_string(
	formatters={'ingreso': '{:.2f}'.format}
)

lineas_informe = [
	"Informe de ventas",
	"=================",
	f"Período analizado: {periodo_inicio} a {periodo_fin}",
	f"Ingresos totales: {total_ingresos:.2f} €",
	f"Producto más vendido (unidades): {mas_vendido} (total {ventas_por_producto.loc[mas_vendido, 'cantidad']} uds)",
	f"Producto con mayores ingresos: {mayor_ingreso} (total {ventas_por_producto.loc[mayor_ingreso, 'ingreso']:.2f} €)",
	"",
	"Ventas por mes (€):",
	ventas_por_mes_texto,
	"",
	"Top 5 productos por ingresos:",
	top5_texto,
	"",
	"Gráficas generadas: ventas_por_mes.png, top5_productos.png",
]

with open('informe.txt', 'w', encoding='utf-8') as archivo_txt:
	archivo_txt.write("\n".join(lineas_informe))

plt.figure(figsize=(6,4))

plt.bar(top5.index, top5['ingreso'], color='#50e3c2')

plt.title("Top 5 Productos por Ingresos")

plt.ylabel("Ingresos (€)")

plt.xlabel("Producto")

plt.tight_layout()

plt.savefig("top5_productos.png")

plt.show()

tabla_mensual_rows = "\n".join(
	f"<tr class=\"border-b border-slate-100 last:border-0\"><td class=\"px-4 py-2 text-left text-slate-600\">{mes}</td><td class=\"px-4 py-2 text-right font-semibold text-slate-900\">{valor:,.2f} €</td></tr>"
	for mes, valor in ventas_por_mes_display.items()
)

tabla_mensual_html = f"""
<div class=\"overflow-hidden rounded-2xl border border-white/10 bg-white/90 shadow-xl\">
<table class=\"min-w-full text-sm\">
<thead class=\"bg-slate-100 text-slate-600 uppercase tracking-wide text-xs\">
<tr><th class=\"px-4 py-3 text-left\">Mes</th><th class=\"px-4 py-3 text-right\">Ingresos (€)</th></tr>
</thead>
<tbody class=\"bg-white text-slate-700\">
{tabla_mensual_rows}
</tbody>
</table>
</div>
"""

top5_rows = "\n".join(
	f"<tr class=\"border-b border-slate-100 last:border-0\"><td class=\"px-4 py-2 text-left text-slate-600\">{producto}</td><td class=\"px-4 py-2 text-center text-slate-700\">{int(unidades)}</td><td class=\"px-4 py-2 text-right font-semibold text-emerald-600\">{ingreso:,.2f} €</td></tr>"
	for producto, unidades, ingreso in zip(top5.index, top5['cantidad'], top5['ingreso'])
)

top5_html = f"""
<div class=\"overflow-hidden rounded-2xl border border-white/10 bg-white/90 shadow-xl\">
<table class=\"min-w-full text-sm\">
<thead class=\"bg-slate-100 text-slate-600 uppercase tracking-wide text-xs\">
<tr><th class=\"px-4 py-3 text-left\">Producto</th><th class=\"px-4 py-3 text-center\">Cantidad (uds)</th><th class=\"px-4 py-3 text-right\">Ingresos (€)</th></tr>
</thead>
<tbody class=\"bg-white text-slate-700\">
{top5_rows}
</tbody>
</table>
</div>
"""

template_path = Path('templates/informe_template.html')
if not template_path.exists():
	raise FileNotFoundError(f"No se encontró la plantilla HTML en {template_path}")

template = Template(template_path.read_text(encoding='utf-8'))

contexto_html = {
	'periodo_inicio': str(periodo_inicio),
	'periodo_fin': str(periodo_fin),
	'total_ingresos': f"{total_ingresos:,.2f} €",
	'mas_vendido': mas_vendido,
	'mas_vendido_unidades': int(ventas_por_producto.loc[mas_vendido, 'cantidad']),
	'mayor_ingreso': mayor_ingreso,
	'mayor_ingreso_ingresos': f"{ventas_por_producto.loc[mayor_ingreso, 'ingreso']:,.2f} €",
	'tabla_mensual': tabla_mensual_html,
	'top5_tabla': top5_html,
	'grafico_mes_src': 'ventas_por_mes.png',
	'grafico_top5_src': 'top5_productos.png',
}

contenido_html = template.substitute(contexto_html)

with open('informe.html', 'w', encoding='utf-8') as archivo_html:
	archivo_html.write(contenido_html)

informe_path = Path('informe.html').resolve()
webbrowser.open(informe_path.as_uri())