from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse, Response
from db.database import cursor
import json
import csv
import io
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.units import inch
import xml.etree.ElementTree as ET
from xml.dom import minidom

router = APIRouter()

def get_all_records():
    cursor.execute("""
        SELECT * FROM searches
        ORDER BY searched_at DESC
    """)
    rows = cursor.fetchall()

    records = []
    for row in rows:
        try:
            forecast = json.loads(row[12]) if row[12] else []
        except:
            forecast = []

        records.append({
            "id": row[0],
            "city": row[1],
            "country": row[2],
            "lat": row[3],
            "lon": row[4],
            "temp": row[5],
            "feels_like": row[6],
            "description": row[7],
            "humidity": row[8],
            "pressure": row[9],
            "wind_speed": row[10],
            "icon": row[11],
            "forecast": forecast,
            "searched_at": row[13]
        })

    return records


@router.get("/export/json")
def export_json():
    """Export data as JSON"""
    try:
        records = get_all_records()

        export_data = {
            "exported_at": datetime.now().isoformat(),
            "total_records": len(records),
            "records": records
        }

        json_str = json.dumps(export_data, indent=2, ensure_ascii=False)

        return StreamingResponse(
            io.StringIO(json_str),
            media_type="application/json",
            headers={
                "Content-Disposition": f"attachment; filename=weather_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/export/csv")
def export_csv():
    """Export data as CSV"""
    try:
        records = get_all_records()

        output = io.StringIO()
        writer = csv.writer(output)

        # Write header
        writer.writerow([
            'ID', 'City', 'Country', 'Latitude', 'Longitude',
            'Temperature (°C)', 'Feels Like (°C)', 'Description',
            'Humidity (%)', 'Pressure (hPa)', 'Wind Speed (m/s)',
            'Icon', 'Searched At'
        ])

        # Write data rows
        for record in records:
            writer.writerow([
                record['id'],
                record['city'],
                record['country'],
                record['lat'],
                record['lon'],
                record['temp'],
                record['feels_like'],
                record['description'],
                record['humidity'],
                record['pressure'],
                record['wind_speed'],
                record['icon'],
                record['searched_at']
            ])

        output.seek(0)

        return StreamingResponse(
            io.StringIO(output.getvalue()),
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename=weather_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/export/xml")
def export_xml():
    """Export data as XML"""
    try:
        records = get_all_records()

        # Create root element
        root = ET.Element('weather_export')
        root.set('exported_at', datetime.now().isoformat())
        root.set('total_records', str(len(records)))

        # Add records
        records_elem = ET.SubElement(root, 'records')

        for record in records:
            record_elem = ET.SubElement(records_elem, 'record')
            record_elem.set('id', str(record['id']))

            # Add child elements
            ET.SubElement(record_elem, 'city').text = str(record['city'])
            ET.SubElement(record_elem, 'country').text = str(record['country'])
            ET.SubElement(record_elem, 'latitude').text = str(record['lat'])
            ET.SubElement(record_elem, 'longitude').text = str(record['lon'])
            ET.SubElement(record_elem, 'temperature').text = str(record['temp'])
            ET.SubElement(record_elem, 'feels_like').text = str(record['feels_like'])
            ET.SubElement(record_elem, 'description').text = str(record['description'])
            ET.SubElement(record_elem, 'humidity').text = str(record['humidity'])
            ET.SubElement(record_elem, 'pressure').text = str(record['pressure'])
            ET.SubElement(record_elem, 'wind_speed').text = str(record['wind_speed'])
            ET.SubElement(record_elem, 'icon').text = str(record['icon'])
            ET.SubElement(record_elem, 'searched_at').text = str(record['searched_at'])

            # Add forecast if exists
            if record['forecast']:
                forecast_elem = ET.SubElement(record_elem, 'forecast')
                for day in record['forecast']:
                    day_elem = ET.SubElement(forecast_elem, 'day')
                    day_elem.set('name', day['day'])
                    ET.SubElement(day_elem, 'temp_min').text = str(day['temp_min'])
                    ET.SubElement(day_elem, 'temp_max').text = str(day['temp_max'])
                    ET.SubElement(day_elem, 'description').text = day['description']
                    ET.SubElement(day_elem, 'icon').text = day['icon']

        # Pretty print XML
        xml_str = minidom.parseString(ET.tostring(root)).toprettyxml(indent="  ")

        return Response(
            content=xml_str,
            media_type="application/xml",
            headers={
                "Content-Disposition": f"attachment; filename=weather_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xml"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/export/markdown")
def export_markdown():
    """Export data as Markdown"""
    try:
        records = get_all_records()

        md = io.StringIO()

        # Header
        md.write("# Weather Data Export\n\n")
        md.write(f"**Exported:** {datetime.now().strftime('%B %d, %Y at %I:%M %p')}\n\n")
        md.write(f"**Total Records:** {len(records)}\n\n")
        md.write("---\n\n")

        # Records
        for i, record in enumerate(records, 1):
            md.write(f"## {i}. {record['city']}, {record['country']}\n\n")

            # Current weather table
            md.write("### Current Weather\n\n")
            md.write("| Metric | Value |\n")
            md.write("|--------|-------|\n")
            md.write(f"| 🌡️ Temperature | {record['temp']}°C |\n")
            md.write(f"| 🤔 Feels Like | {record['feels_like']}°C |\n")
            md.write(f"| ☁️ Description | {record['description'].title()} |\n")
            md.write(f"| 💧 Humidity | {record['humidity']}% |\n")
            md.write(f"| 🎚️ Pressure | {record['pressure']} hPa |\n")
            md.write(f"| 💨 Wind Speed | {record['wind_speed']} m/s |\n")
            md.write(f"| 📍 Coordinates | {record['lat']}, {record['lon']} |\n")
            md.write(f"| 🕐 Searched At | {record['searched_at']} |\n\n")

            # Forecast if exists
            if record['forecast']:
                md.write("### 5-Day Forecast\n\n")
                md.write("| Day | Min Temp | Max Temp | Description |\n")
                md.write("|-----|----------|----------|-------------|\n")
                for day in record['forecast']:
                    md.write(f"| {day['day']} | {day['temp_min']:.1f}°C | {day['temp_max']:.1f}°C | {day['description'].title()} |\n")
                md.write("\n")

            md.write("---\n\n")

        md.seek(0)

        return StreamingResponse(
            io.StringIO(md.getvalue()),
            media_type="text/markdown",
            headers={
                "Content-Disposition": f"attachment; filename=weather_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/export/pdf")
def export_pdf():
    """Export data as PDF"""
    try:
        records = get_all_records()

        # Create PDF buffer
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)

        # Container for elements
        elements = []
        styles = getSampleStyleSheet()

        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=12,
            alignment=1  # Center
        )

        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2563eb'),
            spaceAfter=10
        )

        subheading_style = ParagraphStyle(
            'CustomSubHeading',
            parent=styles['Heading3'],
            fontSize=12,
            textColor=colors.HexColor('#64748b'),
            spaceAfter=8
        )

        # Title
        elements.append(Paragraph("Weather Data Export", title_style))
        elements.append(Paragraph(f"Exported: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", styles['Normal']))
        elements.append(Paragraph(f"Total Records: {len(records)}", styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))

        # Records
        for i, record in enumerate(records, 1):
            # Location heading
            elements.append(Paragraph(f"{i}. {record['city']}, {record['country']}", heading_style))
            elements.append(Spacer(1, 0.1*inch))

            # Current weather table
            elements.append(Paragraph("Current Weather", subheading_style))

            weather_data = [
                ['Metric', 'Value'],
                ['Temperature', f"{record['temp']}°C"],
                ['Feels Like', f"{record['feels_like']}°C"],
                ['Description', record['description'].title()],
                ['Humidity', f"{record['humidity']}%"],
                ['Pressure', f"{record['pressure']} hPa"],
                ['Wind Speed', f"{record['wind_speed']} m/s"],
                ['Coordinates', f"{record['lat']}, {record['lon']}"],
                ['Searched At', record['searched_at']]
            ]

            weather_table = Table(weather_data, colWidths=[2*inch, 3.5*inch])
            weather_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3b82f6')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8fafc')),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e2e8f0')),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')])
            ]))

            elements.append(weather_table)
            elements.append(Spacer(1, 0.2*inch))

            # Forecast if exists
            if record['forecast']:
                elements.append(Paragraph("5-Day Forecast", subheading_style))

                forecast_data = [['Day', 'Min Temp', 'Max Temp', 'Description']]
                for day in record['forecast']:
                    forecast_data.append([
                        day['day'],
                        f"{day['temp_min']:.1f}°C",
                        f"{day['temp_max']:.1f}°C",
                        day['description'].title()
                    ])

                forecast_table = Table(forecast_data, colWidths=[1.2*inch, 1.2*inch, 1.2*inch, 2*inch])
                forecast_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#10b981')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 9),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f0fdf4')),
                    ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#d1fae5')),
                    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 1), (-1, -1), 8)
                ]))

                elements.append(forecast_table)
                elements.append(Spacer(1, 0.2*inch))

            # Page break between records (except last one)
            if i < len(records):
                elements.append(PageBreak())

        # Build PDF
        doc.build(elements)
        buffer.seek(0)

        return StreamingResponse(
            buffer,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=weather_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))