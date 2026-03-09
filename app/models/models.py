from datetime import datetime
import enum
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Boolean, DateTime, Enum
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class RoleEnum(str, enum.Enum):
    admin = "admin"
    vendedor = "vendedor"
    instalador = "instalador"
    finanzas = "finanzas"

class User(Base):
    """
    Usuarios del sistema con Control de Acceso Basado en Roles (RBAC).
    """
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(RoleEnum), default=RoleEnum.vendedor, nullable=False)
    is_active = Column(Boolean, default=True)

class Setting(Base):
    """
    Configuraciones globales como la Tasa BCV (multimoneda).
    """
    __tablename__ = "settings"
    
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String, unique=True, index=True, nullable=False) # e.g., 'tasa_bcv'
    value = Column(String, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Product(Base):
    """
    Inventario gestionado por bultos y cálculo de costo unitario automático.
    """
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    description = Column(String)
    units_per_box = Column(Integer, nullable=False) # 12 o 6
    box_price_usd = Column(Float, nullable=False)
    unit_cost_usd = Column(Float, nullable=False) # Calculado: box_price_usd / units_per_box
    stock_units = Column(Integer, default=0)
    min_stock_alert = Column(Integer, default=5) # Para Alertas de Stock Crítico
    is_active = Column(Boolean, default=True)

class Client(Base):
    """
    Clientes con búsqueda primaria por Cédula o RIF.
    """
    __tablename__ = "clients"
    
    id = Column(Integer, primary_key=True, index=True)
    cedula_rif = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    phone = Column(String)
    whatsapp = Column(String)
    
    vehicles = relationship("Vehicle", back_populates="owner")

class VehicleTypeEnum(str, enum.Enum):
    carro = "carro"
    moto = "moto"

class Vehicle(Base):
    """
    Vehículos con generación de QR único y contador de fidelización.
    """
    __tablename__ = "vehicles"
    
    id = Column(Integer, primary_key=True, index=True)
    placa = Column(String, unique=True, index=True, nullable=False)
    client_id = Column(Integer, ForeignKey("clients.id"))
    vehicle_type = Column(Enum(VehicleTypeEnum), nullable=False)
    brand = Column(String)
    model = Column(String)
    year = Column(Integer)
    qr_code_uuid = Column(String, unique=True, index=True) # Vinculado a URL de historial
    service_count = Column(Integer, default=0) # Para el 6to cambio gratuito/descuento
    
    owner = relationship("Client", back_populates="vehicles")
    services = relationship("Service", back_populates="vehicle")

class Service(Base):
    """
    Servicios e instalaciones de campo con algoritmo de cotización dinámico.
    """
    __tablename__ = "services"
    
    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"))
    installer_id = Column(Integer, ForeignKey("users.id"))
    date = Column(DateTime, default=datetime.utcnow)
    
    current_km = Column(Integer, nullable=False)
    next_service_km = Column(Integer, nullable=False) # Recordatorios: +5k(carro) o +1.5k(moto)
    km_photo_url = Column(String)
    
    # Checklist de Servicio (Módulo 3)
    fluid_levels_ok = Column(Boolean, default=True)
    filters_checked = Column(Boolean, default=True)
    leaks_detected = Column(Boolean, default=False)
    observations = Column(String)
    
    # Firma Digital (Módulo 3)
    signature_url = Column(String)
    
    # Financials - Algoritmo Dinámico:
    # Precio_Venta = (Costo_Insumos) + Costo_Filtro + Margen_Fijo ($15) + Gastos_Logística ($1.50)
    filter_cost_usd = Column(Float, default=0.0)
    fixed_margin_usd = Column(Float, default=15.0)
    logistics_cost_usd = Column(Float, default=1.50)
    total_price_usd = Column(Float, nullable=False)
    total_price_vef = Column(Float, nullable=False)
    exchange_rate_used = Column(Float, nullable=False) # Tasa BCV en el momento del servicio

    # Multimetodo de Pago (Módulo 4)
    amount_usd_cash = Column(Float, default=0.0)
    amount_vef_cash = Column(Float, default=0.0)
    amount_pago_movil = Column(Float, default=0.0)

    vehicle = relationship("Vehicle", back_populates="services")
    installer = relationship("User")
    items = relationship("ServiceItem", back_populates="service")

class ServiceItem(Base):
    """
    Insumos (productos) consumidos durante un servicio.
    """
    __tablename__ = "service_items"
    
    id = Column(Integer, primary_key=True, index=True)
    service_id = Column(Integer, ForeignKey("services.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    quantity = Column(Integer, nullable=False)
    unit_price_usd = Column(Float, nullable=False)
    
    service = relationship("Service", back_populates="items")
    product = relationship("Product")

class ExpenseCategoryEnum(str, enum.Enum):
    gasolina = "gasolina"
    viaticos = "viaticos"
    herramientas = "herramientas"
    otros = "otros"

class Expense(Base):
    """
    Registro de egresos ('Caja Chica').
    """
    __tablename__ = "expenses"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id")) # Usuario de Finanzas
    category = Column(Enum(ExpenseCategoryEnum), nullable=False)
    amount_usd = Column(Float, nullable=False)
    amount_vef = Column(Float, nullable=False)
    description = Column(String)
    date = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User")
