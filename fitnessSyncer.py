import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
import math

# ===== 參數設定 =====
start_time = datetime.fromisoformat("2025-10-29T22:30:00+08:00")
speed_kmh = 10  # 時速 10 公里
duration_minutes = 40  # 持續 40 分鐘
distance_km = (speed_kmh * duration_minutes) / 60  # 總距離

# 成年男性參數 (體重70kg, 年齡30歲, 身高175cm)
weight_kg = 70
age = 30
height_cm = 175

# 台北101附近座標
start_lat = 25.033964
start_lon = 121.564472

# 計算運動數據
met_value = 10.0  # 10 km/h 的 MET 值
calories = met_value * weight_kg * (duration_minutes / 60)
max_hr = 220 - age
avg_hr = int(max_hr * 0.70)  # 慢跑約為70%最大心率
resting_hr = 65
cadence = 160  # 步頻 (步/分鐘)
steps = cadence * duration_minutes

# ===== 生成軌跡點 =====
num_points = 160
track_points = []

for i in range(num_points + 1):
    time_offset = timedelta(seconds=(duration_minutes * 60 * i) / num_points)
    point_time = start_time + time_offset
    
    # 創建橢圓形路徑
    progress = i / num_points
    angle = progress * 2 * math.pi
    lat_offset = 0.003 * math.sin(angle)  # 南北約330米
    lon_offset = 0.004 * math.cos(angle)  # 東西約440米
    
    lat = start_lat + lat_offset
    lon = start_lon + lon_offset
    elevation = 10 + 5 * math.sin(angle * 2)
    hr = avg_hr + int(5 * math.sin(angle * 3))
    
    track_points.append({
        'time': point_time,
        'lat': lat,
        'lon': lon,
        'elevation': elevation,
        'hr': hr
    })

# ===== 生成 GPX 檔案 =====
def create_gpx_file(track_points, filename='running_activity.gpx'):
    gpx = ET.Element('gpx', {
        'version': '1.1',
        'creator': 'Python GPX Generator',
        'xmlns': 'http://www.topografix.com/GPX/1/1',
        'xmlns:xsi': 'http://www.w3.org/2001/XMLSchema-instance',
        'xmlns:gpxtpx': 'http://www.garmin.com/xmlschemas/TrackPointExtension/v1',
        'xsi:schemaLocation': 'http://www.topografix.com/GPX/1/1 http://www.topografix.com/GPX/1/1/gpx.xsd'
    })
    
    metadata = ET.SubElement(gpx, 'metadata')
    time_elem = ET.SubElement(metadata, 'time')
    time_elem.text = track_points[0]['time'].strftime('%Y-%m-%dT%H:%M:%S+08:00')
    
    trk = ET.SubElement(gpx, 'trk')
    name = ET.SubElement(trk, 'name')
    name.text = 'Running Activity - Taipei 101'
    type_elem = ET.SubElement(trk, 'type')
    type_elem.text = 'running'
    
    trkseg = ET.SubElement(trk, 'trkseg')
    
    for point in track_points:
        trkpt = ET.SubElement(trkseg, 'trkpt', {
            'lat': f"{point['lat']:.6f}",
            'lon': f"{point['lon']:.6f}"
        })
        
        ele = ET.SubElement(trkpt, 'ele')
        ele.text = f"{point['elevation']:.1f}"
        
        time_elem = ET.SubElement(trkpt, 'time')
        time_elem.text = point['time'].strftime('%Y-%m-%dT%H:%M:%S+08:00')
        
        extensions = ET.SubElement(trkpt, 'extensions')
        gpxtpx_ext = ET.SubElement(extensions, 'gpxtpx:TrackPointExtension')
        hr = ET.SubElement(gpxtpx_ext, 'gpxtpx:hr')
        hr.text = str(point['hr'])
    
    tree = ET.ElementTree(gpx)
    ET.indent(tree, space='  ')
    tree.write(filename, encoding='utf-8', xml_declaration=True)
    print(f"✓ GPX 檔案已生成: {filename}")

# ===== 生成 TCX 檔案 =====
def create_tcx_file(track_points, filename='running_activity.tcx'):
    tcx = ET.Element('TrainingCenterDatabase', {
        'xmlns': 'http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2',
        'xmlns:xsi': 'http://www.w3.org/2001/XMLSchema-instance',
        'xsi:schemaLocation': 'http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2 http://www.garmin.com/xmlschemas/TrainingCenterDatabasev2.xsd'
    })
    
    activities = ET.SubElement(tcx, 'Activities')
    activity = ET.SubElement(activities, 'Activity', {'Sport': 'Running'})
    
    id_elem = ET.SubElement(activity, 'Id')
    id_elem.text = track_points[0]['time'].strftime('%Y-%m-%dT%H:%M:%S.000Z')
    
    lap = ET.SubElement(activity, 'Lap', {
        'StartTime': track_points[0]['time'].strftime('%Y-%m-%dT%H:%M:%S+08:00')
    })
    
    total_time = ET.SubElement(lap, 'TotalTimeSeconds')
    total_time.text = str(duration_minutes * 60)
    
    distance_elem = ET.SubElement(lap, 'DistanceMeters')
    distance_elem.text = f"{distance_km * 1000:.2f}"
    
    max_speed = ET.SubElement(lap, 'MaximumSpeed')
    max_speed.text = f"{speed_kmh / 3.6:.2f}"
    
    calories_elem = ET.SubElement(lap, 'Calories')
    calories_elem.text = str(int(calories))
    
    avg_hr_elem = ET.SubElement(lap, 'AverageHeartRateBpm')
    avg_hr_value = ET.SubElement(avg_hr_elem, 'Value')
    avg_hr_value.text = str(avg_hr)
    
    max_hr_elem = ET.SubElement(lap, 'MaximumHeartRateBpm')
    max_hr_value = ET.SubElement(max_hr_elem, 'Value')
    max_hr_value.text = str(max(p['hr'] for p in track_points))
    
    intensity = ET.SubElement(lap, 'Intensity')
    intensity.text = 'Active'
    
    cadence_elem = ET.SubElement(lap, 'Cadence')
    cadence_elem.text = str(cadence)
    
    trigger_method = ET.SubElement(lap, 'TriggerMethod')
    trigger_method.text = 'Manual'
    
    track = ET.SubElement(lap, 'Track')
    
    for point in track_points:
        trackpoint = ET.SubElement(track, 'Trackpoint')
        
        time_elem = ET.SubElement(trackpoint, 'Time')
        time_elem.text = point['time'].strftime('%Y-%m-%dT%H:%M:%S+08:00')
        
        position = ET.SubElement(trackpoint, 'Position')
        lat_elem = ET.SubElement(position, 'LatitudeDegrees')
        lat_elem.text = f"{point['lat']:.6f}"
        lon_elem = ET.SubElement(position, 'LongitudeDegrees')
        lon_elem.text = f"{point['lon']:.6f}"
        
        altitude = ET.SubElement(trackpoint, 'AltitudeMeters')
        altitude.text = f"{point['elevation']:.1f}"
        
        idx = track_points.index(point)
        dist = ET.SubElement(trackpoint, 'DistanceMeters')
        dist.text = f"{(idx / len(track_points)) * distance_km * 1000:.2f}"
        
        hr_elem = ET.SubElement(trackpoint, 'HeartRateBpm')
        hr_value = ET.SubElement(hr_elem, 'Value')
        hr_value.text = str(point['hr'])
        
        cadence_tp = ET.SubElement(trackpoint, 'Cadence')
        cadence_tp.text = str(cadence)
    
    creator = ET.SubElement(activity, 'Creator', {'xsi:type': 'Device_t'})
    creator_name = ET.SubElement(creator, 'Name')
    creator_name.text = 'Samsung Health'
    unit_id = ET.SubElement(creator, 'UnitId')
    unit_id.text = '0'
    product_id = ET.SubElement(creator, 'ProductID')
    product_id.text = '0'
    
    tree = ET.ElementTree(tcx)
    ET.indent(tree, space='  ')
    tree.write(filename, encoding='utf-8', xml_declaration=True)
    print(f"✓ TCX 檔案已生成: {filename}")

# ===== 執行生成 =====
print("=" * 50)
print("運動數據摘要:")
print(f"- 距離: {distance_km:.2f} km ({distance_km * 1000:.0f} 米)")
print(f"- 持續時間: {duration_minutes} 分鐘")
print(f"- 卡路里: {calories:.0f} kcal")
print(f"- 平均心率: {avg_hr} bpm")
print(f"- 靜止心率: {resting_hr} bpm")
print(f"- 步數: {steps}")
print(f"- 步頻: {cadence} 步/分")
print("=" * 50)

create_gpx_file(track_points)
create_tcx_file(track_points)

print("\n檔案已成功生成，可直接上傳至 FitnessSyncer！")
