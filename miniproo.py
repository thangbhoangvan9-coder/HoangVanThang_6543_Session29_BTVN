from abc import ABC, abstractmethod
import logging
import re

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - %(message)s",
    handlers=[logging.FileHandler("factory_iot.log", encoding="utf-8")]
)

ERROR_CODES = {
    "ERR-IOT-01": "[Lỗi] (ERR-IOT-01): Mã thiết bị không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng tiền tố quy định.",
    "ERR-IOT-02": "[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.",
    "ERR-IOT-03": "[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0.",
    "ERR-IOT-04": "[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống.",
    "ERR-IOT-05": "[Lỗi] (ERR-IOT-05): Xung đột kiến trúc! Không thể xuất dữ liệu do cấu hình cổng ngoại vi không tương thích.",
    "ERR-IOT-06": "[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 7."
}

def log_and_print_error(code):
    error_msg = ERROR_CODES.get(code, f"[Lỗi]: Mã lỗi không xác định {code}")
    print(error_msg)
    logging.error(f"Error triggered: {code} - {error_msg}")

class BaseDevice(ABC):
    factory_name = "Rikkei Smart Factory"
    base_maintenance_cost = 1000000

    def __init__(self, device_code: str, device_name: str):
        self._device_code = device_code
        self._device_name = device_name.strip().upper()
        self.__operating_hours = 0.0

    @property
    def device_code(self):
        return self._device_code

    @property
    def device_name(self):
        return self._device_name

    @device_name.setter
    def device_name(self, value: str):
        self._device_name = value.strip().upper()

    @property
    def operating_hours(self):
        return self.__operating_hours

    def _add_operating_hours(self, hours: float):
        if hours > 0:
            self.__operating_hours += hours

    @abstractmethod
    def track_performance(self) -> str:
        pass

    @abstractmethod
    def run_diagnostic(self) -> str:
        pass

    def __add__(self, other):
        if not isinstance(other, BaseDevice):
            log_and_print_error("ERR-IOT-04")
            return None
        return self.operating_hours + other.operating_hours

    def __lt__(self, other):
        if not isinstance(other, BaseDevice):
            log_and_print_error("ERR-IOT-04")
            return False
        return self.operating_hours < other.operating_hours

    @staticmethod
    def validate_device_code(device_code: str) -> bool:
        if len(device_code) == 10 and re.match(r"^[A-Za-z]", device_code):
            return True
        return False

    @classmethod
    def update_maintenance_cost(cls, new_cost: float):
        cls.base_maintenance_cost = new_cost
        logging.info(f"Đã cập nhật chi phí bảo trì lớp {cls.__name__} thành {new_cost}")

class ProductionRobot(BaseDevice):
    def __init__(self, device_code: str, device_name: str):
        super().__init__(device_code, device_name)
        self.completed_products = 0

    def track_performance(self) -> str:
        if self.operating_hours == 0:
            oee = 0.0
        else:
            oee = min(100.0, (self.completed_products / (self.operating_hours * 50)) * 100)
        return f"Chỉ số hiệu suất thiết bị tổng thể (OEE): {oee:.1f}%"

    def run_diagnostic(self) -> str:
        status = "Bình thường"
        diag_msg = "Hệ thống cơ khí hoạt động ổn định."
        if self.completed_products > 10000:
            status = "Cảnh báo hệ thống"
            diag_msg = "Sản lượng vượt 10,000 sản phẩm! Khuyến nghị bảo dưỡng khớp trục."
            
        return (f"[{status}]: Thiết bị phát hiện trạng thái {status.lower() if status != 'Bình thường' else 'ổn định'}!\n"
                f"Kết quả chẩn đoán: {diag_msg}\n"
                f"Định mức chi phí bảo trì hệ thống dự kiến: {self.base_maintenance_cost:,} VND")

class ThermalSensor(BaseDevice):
    def __init__(self, device_code: str, device_name: str):
        super().__init__(device_code, device_name)
        self.current_temperature = 25.0
        self.safety_threshold = 80.0

    def track_performance(self) -> str:
        temp_variance = abs(self.current_temperature - 25.0)
        return f"Biên độ nhiệt độ phân xưởng hiện tại biến động: {temp_variance:.1f}°C"

    def run_diagnostic(self) -> str:
        status = "Bình thường"
        diag_msg = "Nhiệt độ nằm trong dải an toàn cho phép."
        if self.current_temperature > self.safety_threshold:
            status = "Cảnh báo hệ thống"
            diag_msg = f"Nguy hiểm: Vượt ngưỡng nhiệt! (Nhiệt độ hiện tại: {self.current_temperature}°C / Ngưỡng an toàn: {self.safety_threshold}°C)"
            
        return (f"[{status}]: Thiết bị phát hiện trạng thái {status.lower() if status != 'Bình thường' else 'ổn định'}!\n"
                f"Kết quả chẩn đoán: {diag_msg}\n"
                f"Định mức chi phí bảo trì hệ thống dự kiến: {self.base_maintenance_cost:,} VND")

class HybridSmartActuator(ProductionRobot, ThermalSensor):
    def __init__(self, device_code: str, device_name: str):
        super().__init__(device_code, device_name)

    def track_performance(self) -> str:
        robot_perf = ProductionRobot.track_performance(self)
        sensor_perf = ThermalSensor.track_performance(self)
        return f"[Hệ thống Lai tích hợp]:\n  + {robot_perf}\n  + {sensor_perf}"

    def run_diagnostic(self) -> str:
        if self.current_temperature > self.safety_threshold:
            return ThermalSensor.run_diagnostic(self)
        return ProductionRobot.run_diagnostic(self)

class MQTTEngineGateway:
    def process_stream(self, device_id: str, payload: dict):
        print("[Hệ thống MQTT Engine]: Đang khởi tạo băng thông kết nối dữ liệu IoT...")
        print("Xác thực cổng ngoại vi bằng Duck Typing thành công!")
        print(f"Dữ liệu của thiết bị {device_id} đã được đóng gói và xuất chuỗi luồng thành công.")
        logging.info(f"MQTT telemetry exported for {device_id}")

class ERPReportGateway:
    def process_stream(self, device_id: str, payload: dict):
        print("[Hệ thống ERP Gateway]: Đang thiết lập phiên cấu trúc dữ liệu XML/JSON...")
        print("Xác thực cổng ngoại vi bằng Duck Typing thành công!")
        print(f"Đồng bộ số liệu của thiết bị {device_id} vào hệ thống quản trị ERP doanh nghiệp thành công.")
        logging.info(f"ERP metric synchronized for {device_id}")

def export_telemetry_data(data_gateway, device_object: BaseDevice):
    if hasattr(data_gateway, "process_stream") and callable(getattr(data_gateway, "process_stream")):
        payload = {
            "name": device_object.device_name,
            "hours": device_object.operating_hours,
            "type": device_object.__class__.__name__
        }
        data_gateway.process_stream(device_object.device_code, payload)
    else:
        log_and_print_error("ERR-IOT-05")

def main():
    devices_list = []
    current_device = None

    while True:
        print("\n=======================================================")
        print("   RIKKEI SMART FACTORY IOT SIMULATOR SYSTEM MENU   ")
        print("=======================================================")
        print("1. Đăng ký & Khởi tạo thiết bị IoT mới")
        print("2. Xem thông tin thiết bị & Thứ tự kế thừa (MRO)")
        print("3. Check-in giờ vận hành & Cập nhật chỉ số hiệu suất")
        print("4. Thực thi quy trình tự chẩn đoán kỹ thuật (Diagnostic)")
        print("5. Cộng gộp thời gian tải & So sánh hao mòn (Overloading)")
        print("6. Xuất dữ liệu vận hành ra Cổng ngoại vi (Duck Typing)")
        print("7. Thoát chương trình")
        print("-------------------------------------------------------")
        
        choice = input("Chọn chức năng (1-7): ").strip()
        
        if choice == "1":
            print("\n--- ĐĂNG KÝ THIẾT BỊ IOT MỚI ---")
            print("1. Production Robot (Robot sản xuất lắp ráp)")
            print("2. Thermal Sensor (Cảm biến nhiệt độ)")
            print("3. Hybrid Smart Actuator (Thiết bị truyền động lai)")
            
            type_choice = input("Chọn phân loại thiết bị (1-3): ").strip()
            if type_choice not in ["1", "2", "3"]:
                log_and_print_error("ERR-IOT-03")
                continue
                
            code = input("Nhập mã thiết bị 10 ký tự: ").strip()
            if not BaseDevice.validate_device_code(code):
                log_and_print_error("ERR-IOT-01")
                continue
                
            name = input("Nhập tên thiết bị: ")
            
            if type_choice == "1":
                current_device = ProductionRobot(code, name)
                print("[Thành công]: Đăng ký Robot sản xuất thành công!")
            elif type_choice == "2":
                current_device = ThermalSensor(code, name)
                print("[Thành công]: Đăng ký Cảm biến nhiệt độ thành công!")
            elif type_choice == "3":
                current_device = HybridSmartActuator(code, name)
                print("[Thành công]: Đăng ký Thiết bị truyền động lai thành công!")
                
            print(f"Tên thiết bị: {current_device.device_name}")
            devices_list.append(current_device)
            logging.info(f"Đăng ký thành công thiết bị {code} - {current_device.__class__.__name__}")

        elif choice in ["2", "3", "4", "5", "6"]:
            if current_device is None:
                log_and_print_error("ERR-IOT-02")
                continue
                
            if choice == "2":
                print("\n--- THÔNG TIN THIẾT BỊ HIỆN TẠI ---")
                print(f"Loại thiết bị: {current_device.__class__.__name__}")
                print(f"Nhà máy: {current_device.factory_name}")
                print(f"Mã thiết bị: {current_device.device_code}")
                print(f"Tên thiết bị: {current_device.device_name}")
                print(f"Số giờ vận hành: {current_device.operating_hours} giờ")
                
                if hasattr(current_device, "completed_products"):
                    print(f"Sản phẩm hoàn thành: {current_device.completed_products} sản phẩm")
                if hasattr(current_device, "current_temperature"):
                    print(f"Nhiệt độ hiện tại: {current_device.current_temperature} độ C")
                    
                mro_list = [cls.__name__ for cls in current_device.__class__.__mro__]
                print(f"[Hệ thống MRO]: {' -> '.join(mro_list)}")

            elif choice == "3":
                print("\n--- GHI NHẬN SỐ LIỆU VẬN HÀNH ---")
                try:
                    hours_input = input("Nhập số giờ chạy mới phát sinh: ").strip()
                    hours = float(hours_input)
                    if hours <= 0:
                        raise ValueError()
                        
                    if hasattr(current_device, "completed_products"):
                        prod_input = input("Nhập số lượng sản phẩm hoàn thành mới bổ sung: ").strip()
                        prod = int(prod_input)
                        if prod < 0:
                            raise ValueError()
                        current_device.completed_products += prod
                        
                    if hasattr(current_device, "current_temperature"):
                        temp_input = input("Nhập thông số chỉ số nhiệt độ đo được hiện tại: ").strip()
                        temp = float(temp_input)
                        current_device.current_temperature = temp
                        
                    current_device._add_operating_hours(hours)
                    
                    print("[Thành công]: Đã cập nhật số liệu vận hành.")
                    print(f"Tổng số giờ chạy tích lũy: {current_device.operating_hours} giờ.")
                    print(current_device.track_performance())
                except ValueError:
                    log_and_print_error("ERR-IOT-03")

            elif choice == "4":
                print("\n--- QUY TRÌNH TỰ CHẨN ĐOÁN LỖI KỸ THUẬT ---")
                print(current_device.run_diagnostic())

            elif choice == "5":
                print("\n--- KIỂM KÊ & SO SÁNH TẢI (OPERATOR OVERLOADING) ---")
                print(f"Thiết bị hiện tại (A): {current_device.device_code} (Số giờ chạy: {current_device.operating_hours} giờ)")
                
                other_devices = [d for d in devices_list if d.device_code != current_device.device_code]
                if not other_devices:
                    print("[Thông báo]: Hệ thống chưa có thiết bị thứ hai nào khác để thực hiện so sánh đối ứng.")
                    continue
                    
                print("Danh sách thiết bị khả dụng trong hệ thống:")
                for idx, dev in enumerate(other_devices):
                    print(f"  [{idx + 1}] Mã: {dev.device_code} ({dev.device_name} - Giờ chạy: {dev.operating_hours} giờ)")
                    
                target_idx_input = input("Chọn số thứ tự thiết bị đối ứng (B) từ danh sách: ").strip()
                try:
                    target_idx = int(target_idx_input) - 1
                    if target_idx < 0 or target_idx >= len(other_devices):
                        raise ValueError()
                    device_b = other_devices[target_idx]
                except ValueError:
                    log_and_print_error("ERR-IOT-03")
                    continue
                
                if current_device < device_b:
                    res_lt = f"Hao mòn (số giờ chạy) của thiết bị A ÍT HƠN thiết bị B."
                else:
                    res_lt = f"Hao mòn (số giờ chạy) của thiết bị A KHÔNG ÍT HƠN thiết bị B."
                    
                total_hours = current_device + device_b
                
                print(f"[Kết quả So sánh (__lt__)]: {res_lt}")
                print(f"[Kết quả Tổng hợp (__add__)]: Tổng thời gian tải vận hành của cả 2 thiết bị là: {total_hours} giờ.")

            elif choice == "6":
                print("\n--- XUẤT DỮ LIỆU VẬN HÀNH RA CỔNG NGOẠI VI ---")
                print("1. Xuất dữ liệu qua cổng MQTT (Cloud Stream)")
                print("2. Đồng bộ số liệu vào hệ thống quản trị ERP")
                
                gw_choice = input("Chọn cổng kết nối ngoại vi (1-2): ").strip()
                if gw_choice == "1":
                    gateway = MQTTEngineGateway()
                elif gw_choice == "2":
                    gateway = ERPReportGateway()
                else:
                    log_and_print_error("ERR-IOT-06")
                    continue
                    
                export_telemetry_data(gateway, current_device)

        elif choice == "7":
            print("\nCảm ơn bạn đã sử dụng hệ thống Quản lý Thiết bị Rikkei Smart Factory IoT Pro!")
            break
        else:
            log_and_print_error("ERR-IOT-06")

if __name__ == "__main__":
    main()