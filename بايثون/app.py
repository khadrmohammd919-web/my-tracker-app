import streamlit as st
import phonenumbers
from phonenumbers import geocoder, carrier, timezone
import folium
from streamlit_folium import st_folium
from geopy.distance import geodesic
import streamlit.components.v1 as components

# إعدادات الصفحة الرئيسية
st.set_page_config(page_title="المنصة الذكية للتتبع والخدمات", layout="wide", page_icon="🚀")

st.title("🚀 المنصة الذكية لإدارة الأرقام والتتبع الجغرافي")
st.caption("تطبيق متكامل بلغة Python بالكامل - إعداد وتنفيذ: خضر")

# ----------------------------------------------------
# تهيئة قاعدة البيانات المؤقتة (حفظ البيانات أثناء التنقل)
# ----------------------------------------------------
if "family_members" not in st.session_state:
    st.session_state.family_members = [
        {"name": "أحمد (أخ)", "phone": "+201012345678", "lat": 30.0444, "lng": 31.2357}
    ]

if "fleet_drivers" not in st.session_state:
    st.session_state.fleet_drivers = [
        {"name": "السائق السعيد", "phone": "+201198765432", "lat": 30.0500, "lng": 31.2400}
    ]

# القائمة الجانبية للتنقل
option = st.sidebar.radio(
    "📌 اختر الخدمة المطلوبة:",
    [
        "1. فحص وتدقيق رقم الهاتف",
        "2. لوحة تتبع العائلة والأطفال",
        "3. إدارة أسطول الشحن والتوصيل",
        "4. رابط التتبع واستقبال الـ GPS الحقيقي"
    ]
)

# ----------------------------------------------------
# 1. فحص وتدقيق رقم الهاتف المطور
# ----------------------------------------------------
if option == "1. فحص وتدقيق رقم الهاتف":
    st.header("🔍 فحص وتحليل بيانات الرقم")
    st.write("يقوم هذا القسم بتحليل الرمز الدولي، الشركة المشغلة، والنطاق الزمني للرقم.")
    
    raw_number = st.text_input("أدخل رقم الهاتف (مثال: 01012345678 أو +201012345678):")
    
    if st.button("شغّل الفحص"):
        if raw_number:
            try:
                # إضافة كود مصر تلقائياً لو المبرمج أو المستخدم كتب الرقم محلي
                formatted_input = raw_number.strip()
                if not formatted_input.startswith("+"):
                    if formatted_input.startswith("0"):
                        formatted_input = "+20" + formatted_input[1:]
                    else:
                        formatted_input = "+20" + formatted_input
                
                parsed_num = phonenumbers.parse(formatted_input, None)
                
                if phonenumbers.is_valid_number(parsed_num):
                    st.success("✅ الرقم صحيح ومعتمد دولياً!")
                    
                    c1, c2, c3 = st.columns(3)
                    with c1:
                        country = geocoder.description_for_number(parsed_num, "ar")
                        st.metric("الدولة / المنطقة", country if country else "مصر")
                    with c2:
                        company = carrier.name_for_number(parsed_num, "ar")
                        st.metric("شركة الاتصالات", company if company else "غير محددة")
                    with c3:
                        tz = timezone.time_zones_for_number(parsed_num)
                        st.metric("التوقيت الزمني", tz[0] if tz else "Africa/Cairo")
                else:
                    st.error("❌ الرقم غير صحيح! تأكد من عدد الأرقام وكتابة الرقم بشكل مضبوط.")
            except Exception as e:
                st.error("حدث خطأ أثناء قراءة الرقم، تأكد من الصيغة.")
        else:
            st.warning("يرجى كتابة رقم الهاتف أولاً.")

# ----------------------------------------------------
# 2. لوحة تتبع العائلة والأطفال (تفاعلية وثابتة)
# ----------------------------------------------------
elif option == "2. لوحة تتبع العائلة والأطفال":
    st.header("👨‍👩‍👧‍👦 لوحة تتبع أفراد العائلة")
    
    col_form, col_map = st.columns([1, 2])
    
    with col_form:
        st.subheader("إضافة فرد جديد")
        new_name = st.text_input("اسم الفرد:")
        new_phone = st.text_input("رقم الهاتف:")
        
        # اختيار موقع افتراضي كبداية
        new_lat = st.number_input("خط العرض (Latitude):", value=30.0444, format="%.4f")
        new_lng = st.number_input("خط الطول (Longitude):", value=31.2357, format="%.4f")
        
        if st.button("حفظ وحفظ الموقع"):
            if new_name and new_phone:
                st.session_state.family_members.append({
                    "name": new_name, "phone": new_phone, "lat": new_lat, "lng": new_lng
                })
                st.success(f"تم حفظ {new_name} في القائمة!")
            else:
                st.warning("يرجى كتابة الاسم والرقم.")

    with col_map:
        st.subheader("📍 الخريطة الحية للمسجلين")
        map_fam = folium.Map(location=[30.0444, 31.2357], zoom_start=11)
        
        for item in st.session_state.family_members:
            folium.Marker(
                [item["lat"], item["lng"]],
                popup=f"{item['name']} - {item['phone']}",
                tooltip=item["name"],
                icon=folium.Icon(color="green", icon="user")
            ).add_to(map_fam)
            
        st_folium(map_fam, width=700, height=400)
    
    st.subheader("📋 قائمة المسجلين حالياً")
    st.table(st.session_state.family_members)

# ----------------------------------------------------
# 3. إدارة أسطول الشحن والتوصيل
# ----------------------------------------------------
elif option == "3. إدارة أسطول الشحن والتوصيل":
    st.header("🚚 نظام متابعة سيارات ومندوبي التوصيل")
    
    hq_coords = (30.0444, 31.2357) # إحداثيات المخزن الرئيسي (القاهرة)
    st.info("🏢 موقع المقر الرئيسي للمخزن: (30.0444, 31.2357)")
    
    driver_names = [d["name"] for d in st.session_state.fleet_drivers]
    selected_driver_name = st.selectbox("اختر المندوب لمتابعة مساره:", driver_names)
    
    driver_data = next(d for d in st.session_state.fleet_drivers if d["name"] == selected_driver_name)
    driver_coords = (driver_data["lat"], driver_data["lng"])
    
    # حساب المسافة الكيلومترية بـ geopy
    dist_km = geodesic(hq_coords, driver_coords).km
    st.metric(label=f"المسافة بين {selected_driver_name} والمقـر الرئيسي", value=f"{dist_km:.2f} كم")
    
    # رسم الخريطة والخط المساري
    map_fleet = folium.Map(location=hq_coords, zoom_start=12)
    folium.Marker(hq_coords, popup="المخزن الرئيسي", icon=folium.Icon(color="red", icon="home")).add_to(map_fleet)
    folium.Marker(driver_coords, popup=driver_data["name"], icon=folium.Icon(color="blue", icon="truck")).add_to(map_fleet)
    folium.PolyLine([hq_coords, driver_coords], color="blue", weight=3, opacity=0.8).add_to(map_fleet)
    
    st_folium(map_fleet, width=900, height=400)

# ----------------------------------------------------
# 4. رابط التتبع واستقبال الـ GPS الحقيقي
# ----------------------------------------------------
elif option == "4. رابط التتبع واستقبال الـ GPS الحقيقي":
    st.header("🔗 رابط التتبع والالتقاط الحي")
    
    st.write("أدخل رقم الهاتف لإنشاء رابط التتبع الخاص به:")
    target_p = st.text_input("رقم العميل/الشخص:")
    
    if st.button("إنشاء الرابط"):
        if target_p:
            st.success("تم توليد الرابط الخاص بالعميل بنجاح:")
            st.code(f"https://khadr-tracker.streamlit.app/?track={target_p}", language="text")
            st.info("💡 عند فتح هذا الرابط في الموبايل، سيطلب المتصفح إذن الـ GPS وإرسال الموقع فوراً.")
        else:
            st.warning("يرجى إدخال الرقم.")
            
    st.divider()
    st.subheader("🌐 استخراج موقع جهازك الحقيقي الآن (HTML5 GPS):")
    st.write("اضغط على الزر أدناه للسماح للمتصفح بإعطاء إحداثياتك الحقيقية:")
    
    # كود JavaScript لجلب موقع الجهاز الحقيقي بجد
    gps_code = """
    <script>
    function getLocation() {
      if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(showPosition);
      } else { 
        document.getElementById("location_output").innerHTML = "الـ GPS غير مدعوم في هذا المتصفح.";
      }
    }

    function showPosition(position) {
      document.getElementById("location_output").innerHTML = 
      "<b>خط العرض (Latitude):</b> " + position.coords.latitude + 
      "<br><b>خط الطول (Longitude):</b> " + position.coords.longitude;
    }
    </script>
    <button onclick="getLocation()" style="padding:10px 20px; background-color:#4CAF50; color:white; border:none; border-radius:5px; cursor:pointer;">
        📍 اضغط هنا لمشاركة موقعك الحقيقي (GPS)
    </button>
    <div id="location_output" style="margin-top:15px; font-family:sans-serif;"></div>
    """
    components.html(gps_code, height=150)