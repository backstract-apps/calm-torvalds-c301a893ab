from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AgentAlerts(Base):
    __tablename__ = "agent_alerts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    plot_id = Column(Integer)
    agent_type = Column(String)
    severity_level = Column(Integer, nullable=True)
    alert_message = Column(String)
    animation_key = Column(String, nullable=True)
    recommended_action = Column(String, nullable=True)
    is_read = Column(Integer, nullable=True)
    triggered_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AgentStatus(Base):
    __tablename__ = "agent_status"

    id = Column(Integer, primary_key=True, autoincrement=True)
    agent_type = Column(String)
    is_active = Column(Integer, nullable=True)
    last_response_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    last_alert_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    status_message = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BroadcastAlertRecipients(Base):
    __tablename__ = "broadcast_alert_recipients"

    id = Column(Integer, primary_key=True, autoincrement=True)
    broadcast_alert_id = Column(Integer)
    farmer_id = Column(Integer)
    is_read = Column(Integer, nullable=True)
    read_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BroadcastAlerts(Base):
    __tablename__ = "broadcast_alerts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    officer_id = Column(Integer)
    title = Column(String)
    message = Column(String)
    animation_key = Column(String, nullable=True)
    target_region = Column(String, nullable=True)
    sent_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ChatMessages(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer)
    role = Column(String)
    content = Column(String)
    agent_type = Column(String, nullable=True)
    animation_key = Column(String, nullable=True)
    voice_audio_url = Column(String, nullable=True)
    sent_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ChatSessions(Base):
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    farmer_id = Column(Integer)
    agent_type = Column(String, nullable=True)
    messages = Column(String, nullable=True)
    started_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    ended_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ClimateReadings(Base):
    __tablename__ = "climate_readings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    plot_id = Column(Integer)
    temperature_celsius = Column(Float, nullable=True)
    humidity_percent = Column(Float, nullable=True)
    rainfall_mm = Column(Float, nullable=True)
    forecast_icon_key = Column(String, nullable=True)
    heat_stress_flag = Column(Integer, nullable=True)
    frost_risk_flag = Column(Integer, nullable=True)
    recorded_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FarmPlots(Base):
    __tablename__ = "farm_plots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    farmer_id = Column(Integer)
    plot_name = Column(String)
    area_acres = Column(Float, nullable=True)
    crop_type = Column(String, nullable=True)
    sowing_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    location_polygon = Column(String, nullable=True)
    soil_type = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Farmers(Base):
    __tablename__ = "farmers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    phone_number = Column(String, nullable=True)
    preferred_language = Column(String, nullable=True)
    location_coordinates = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FieldOfficers(Base):
    __tablename__ = "field_officers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    phone_number = Column(String, nullable=True)
    assigned_region = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class IrrigationSchedules(Base):
    __tablename__ = "irrigation_schedules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    plot_id = Column(Integer)
    farmer_id = Column(Integer)
    schedule_date = Column(String)
    recommended_volume_liters = Column(Float, nullable=True)
    weather_icon_key = Column(String, nullable=True)
    is_reminder_set = Column(Integer, nullable=True)
    reminder_sent_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NdviReadings(Base):
    __tablename__ = "ndvi_readings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    plot_id = Column(Integer)
    ndvi_value = Column(Float)
    health_band = Column(String, nullable=True)
    color_overlay_key = Column(String, nullable=True)
    recorded_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NotificationPreferences(Base):
    __tablename__ = "notification_preferences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    farmer_id = Column(Integer)
    pest_alerts_enabled = Column(Integer, nullable=True)
    climate_alerts_enabled = Column(Integer, nullable=True)
    ndvi_alerts_enabled = Column(Integer, nullable=True)
    crop_health_alerts_enabled = Column(Integer, nullable=True)
    irrigation_alerts_enabled = Column(Integer, nullable=True)
    push_notifications_enabled = Column(Integer, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PestDetections(Base):
    __tablename__ = "pest_detections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    plot_id = Column(Integer)
    pest_name = Column(String, nullable=True)
    severity_level = Column(Integer, nullable=True)
    detection_confidence = Column(Float, nullable=True)
    recommended_treatment = Column(String, nullable=True)
    animation_key = Column(String, nullable=True)
    detected_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SeasonalInsights(Base):
    __tablename__ = "seasonal_insights"

    id = Column(Integer, primary_key=True, autoincrement=True)
    farmer_id = Column(Integer)
    plot_id = Column(Integer)
    insight_month = Column(Integer)
    insight_year = Column(Integer)
    pest_alert_count = Column(Integer, nullable=True)
    irrigation_event_count = Column(Integer, nullable=True)
    avg_ndvi_value = Column(Float, nullable=True)
    avg_temperature_celsius = Column(Float, nullable=True)
    summary_animation_key = Column(String, nullable=True)
    generated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class VoiceInputs(Base):
    __tablename__ = "voice_inputs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer)
    farmer_id = Column(Integer)
    audio_url = Column(String, nullable=True)
    transcribed_text = Column(String, nullable=True)
    detected_language = Column(String, nullable=True)
    recorded_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


