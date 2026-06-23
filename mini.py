from abc import ABC, abstractmethod
import logging

logging.basicConfig(
    filename="factory.log",
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


class BaseDevice(ABC):

    factory_name = "Rikkei Smart Factory"
    base_maintenance_cost = 1000000

    def __init__(self, device_code, device_name, operating_hours=0):
        self.device_code = device_code
        self.device_name = device_name
        self.__operating_hours = operating_hours

    @property
    def operating_hours(self):
        return self.__operating_hours

    def add_hours(self, hours):
        self.__operating_hours += hours

    @property
    def device_name(self):
        return self.__device_name

    @device_name.setter
    def device_name(self, value):
        self.__device_name = " ".join(value.strip().upper().split())

    @staticmethod
    def validate_device_code(device_code):
        return len(device_code) == 10 and device_code[0].isalpha()

    @classmethod
    def update_maintenance_cost(cls, new_cost):
        cls.base_maintenance_cost = new_cost

    @abstractmethod
    def track_performance(self):
        pass

    @abstractmethod
    def run_diagnostic(self):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseDevice):
            raise TypeError("ERR-IOT-04")
        return self.operating_hours + other.operating_hours

    def __lt__(self, other):
        if not isinstance(other, BaseDevice):
            raise TypeError("ERR-IOT-04")
        return self.operating_hours < other.operating_hours


class ProductionRobot(BaseDevice):

    def __init__(self, device_code, device_name,
                 operating_hours=0, completed_products=0):

        super().__init__(
            device_code,
            device_name,
            operating_hours
        )

        self.completed_products = completed_products

    def track_performance(self):

        if self.operating_hours == 0:
            return 0

        return round(
            self.completed_products /
            self.operating_hours,
            2
        )

    def run_diagnostic(self):

        if self.completed_products > 10000:
            return "Cảnh báo: Cần bảo dưỡng Robot"

        return "Robot hoạt động ổn định"


class ThermalSensor(BaseDevice):

    def __init__(self, device_code, device_name,
                 operating_hours=0,
                 current_temperature=0,
                 safety_threshold=80):

        super().__init__(
            device_code,
            device_name,
            operating_hours
        )

        self.current_temperature = current_temperature
        self.safety_threshold = safety_threshold

    def track_performance(self):

        return abs(
            self.safety_threshold -
            self.current_temperature
        )

    def run_diagnostic(self):

        if self.current_temperature > self.safety_threshold:

            return (
                f"Nguy hiểm: Vượt ngưỡng nhiệt! "
                f"({self.current_temperature}/{self.safety_threshold})"
            )

        return "Nhiệt độ an toàn"


class HybridSmartActuator(
        ProductionRobot,
        ThermalSensor):

    def __init__(
            self,
            device_code,
            device_name,
            operating_hours=0,
            completed_products=0,
            current_temperature=0,
            safety_threshold=80):

        BaseDevice.__init__(
            self,
            device_code,
            device_name,
            operating_hours
        )

        self.completed_products = completed_products
        self.current_temperature = current_temperature
        self.safety_threshold = safety_threshold


class MQTTEngineGateway:

    def process_stream(self, device):

        print(
            "[Hệ thống MQTT Engine]: "
            "Đang khởi tạo băng thông kết nối dữ liệu IoT..."
        )

        print(
            f"Dữ liệu của thiết bị "
            f"{device.device_code} "
            f"đã được xuất thành công."
        )


class ERPReportGateway:

    def process_stream(self, device):

        print(
            f"ERP đã nhận dữ liệu của "
            f"thiết bị {device.device_code}"
        )


def export_telemetry_data(
        data_gateway,
        device_object):

    try:

        data_gateway.process_stream(
            device_object
        )

        print(
            "Xác thực cổng ngoại vi "
            "bằng Duck Typing thành công!"
        )

    except AttributeError:

        raise TypeError("ERR-IOT-05")


devices_list = []
current_device = None


while True:

    print("""
=============================
RIKKEI SMART FACTORY IOT
=============================
1. Đăng ký thiết bị
2. Xem thông tin thiết bị
3. Check-in vận hành
4. Diagnostic
5. Operator Overloading
6. Export dữ liệu
7. Thoát
=============================
""")

    try:

        choice = int(
            input(
                "Chọn chức năng (1-7): "
            )
        )

        if choice == 1:

            print("\n--- ĐĂNG KÝ THIẾT BỊ ---")

            print("1. Production Robot")
            print("2. Thermal Sensor")
            print("3. Hybrid Smart Actuator")

            device_type = int(
                input("Chọn loại: ")
            )

            code = input(
                "Nhập mã thiết bị: "
            )

            if not BaseDevice.validate_device_code(code):

                print(
                    "[Lỗi] (ERR-IOT-01): "
                    "Mã thiết bị không hợp lệ!"
                )

                continue

            name = input(
                "Nhập tên thiết bị: "
            )

            if device_type == 1:

                current_device = ProductionRobot(
                    code,
                    name
                )

                print(
                    "[Thành công]: "
                    "Đăng ký Robot thành công!"
                )

            elif device_type == 2:

                temp = float(
                    input(
                        "Nhiệt độ hiện tại: "
                    )
                )

                current_device = ThermalSensor(
                    code,
                    name,
                    current_temperature=temp
                )

                print(
                    "[Thành công]: "
                    "Đăng ký Sensor thành công!"
                )

            elif device_type == 3:

                product = int(
                    input(
                        "Sản phẩm hoàn thành: "
                    )
                )

                temp = float(
                    input(
                        "Nhiệt độ hiện tại: "
                    )
                )

                current_device = HybridSmartActuator(
                    code,
                    name,
                    completed_products=product,
                    current_temperature=temp
                )

                print(
                    "[Thành công]: "
                    "Đăng ký Hybrid thành công!"
                )

            devices_list.append(
                current_device
            )

            print(
                "Tên thiết bị:",
                current_device.device_name
            )

        elif choice == 2:

            if current_device is None:

                print(
                    "[Lỗi] (ERR-IOT-02): "
                    "Chưa có thiết bị!"
                )

                continue

            print("\n--- THÔNG TIN ---")

            print(
                "Loại:",
                type(current_device).__name__
            )

            print(
                "Nhà máy:",
                current_device.factory_name
            )

            print(
                "Mã:",
                current_device.device_code
            )

            print(
                "Tên:",
                current_device.device_name
            )

            print(
                "Giờ chạy:",
                current_device.operating_hours
            )

            if hasattr(
                    current_device,
                    "completed_products"):

                print(
                    "Sản phẩm:",
                    current_device.completed_products
                )

            if hasattr(
                    current_device,
                    "current_temperature"):

                print(
                    "Nhiệt độ:",
                    current_device.current_temperature
                )

            print(
                "\n[MRO]:",
                " -> ".join(
                    cls.__name__
                    for cls in
                    current_device.__class__.mro()
                )
            )

        elif choice == 3:

            if current_device is None:

                print(
                    "[Lỗi] (ERR-IOT-02): "
                    "Chưa có thiết bị!"
                )

                continue

            try:

                hours = float(
                    input(
                        "Nhập số giờ chạy: "
                    )
                )

                if hours <= 0:
                    raise ValueError

                current_device.add_hours(hours)

                if hasattr(
                        current_device,
                        "completed_products"):

                    product = int(
                        input(
                            "Sản phẩm mới: "
                        )
                    )

                    current_device.completed_products += product

                print(
                    "[Thành công]: "
                    "Đã cập nhật!"
                )

                print(
                    "Hiệu suất:",
                    current_device.track_performance()
                )

            except:

                print(
                    "[Lỗi] (ERR-IOT-03): "
                    "Dữ liệu không hợp lệ!"
                )

        elif choice == 4:

            if current_device is None:

                print(
                    "[Lỗi] (ERR-IOT-02): "
                    "Chưa có thiết bị!"
                )

                continue

            print(
                current_device.run_diagnostic()
            )

            print(
                "Chi phí bảo trì:",
                f"{BaseDevice.base_maintenance_cost:,}",
                "VND"
            )

        elif choice == 5:

            if len(devices_list) < 2:

                print(
                    "Cần ít nhất 2 thiết bị."
                )

                continue

            other = devices_list[0]

            if other == current_device:
                other = devices_list[1]

            try:

                print(
                    "Tổng giờ chạy:",
                    current_device + other
                )

                if current_device < other:

                    print(
                        "Thiết bị hiện tại "
                        "hao mòn ít hơn."
                    )

                else:

                    print(
                        "Thiết bị hiện tại "
                        "hao mòn nhiều hơn "
                        "hoặc bằng."
                    )

            except TypeError:

                print(
                    "[Lỗi] (ERR-IOT-04): "
                    "Không thể so sánh."
                )

        elif choice == 6:

            if current_device is None:

                print(
                    "[Lỗi] (ERR-IOT-02): "
                    "Chưa có thiết bị!"
                )

                continue

            print("1. MQTT")
            print("2. ERP")

            gateway_choice = int(
                input(
                    "Chọn cổng: "
                )
            )

            if gateway_choice == 1:

                gateway = MQTTEngineGateway()

            else:

                gateway = ERPReportGateway()

            try:

                export_telemetry_data(
                    gateway,
                    current_device
                )

            except TypeError:

                print(
                    "[Lỗi] (ERR-IOT-05): "
                    "Gateway không hợp lệ!"
                )

        elif choice == 7:

            print(
                "Cảm ơn bạn đã sử dụng hệ thống!"
            )

            break

        else:

            print(
                "[Lỗi] (ERR-IOT-06): "
                "Lựa chọn không hợp lệ!"
            )

    except Exception as e:

        logging.error(str(e))

        print(
            "[Lỗi] (ERR-IOT-06): "
            "Lựa chọn không hợp lệ!"
        )