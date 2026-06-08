from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AgentAlerts(BaseModel):
    plot_id: int
    agent_type: str
    severity_level: Optional[Union[int, float]]=None
    alert_message: str
    animation_key: Optional[str]=None
    recommended_action: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    triggered_at_dt: Optional[Any]=None


class ReadAgentAlerts(BaseModel):
    plot_id: int
    agent_type: str
    severity_level: Optional[Union[int, float]]=None
    alert_message: str
    animation_key: Optional[str]=None
    recommended_action: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    triggered_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AgentStatus(BaseModel):
    agent_type: str
    is_active: Optional[Union[int, float]]=None
    last_response_dt: Optional[Any]=None
    last_alert_dt: Optional[Any]=None
    status_message: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadAgentStatus(BaseModel):
    agent_type: str
    is_active: Optional[Union[int, float]]=None
    last_response_dt: Optional[Any]=None
    last_alert_dt: Optional[Any]=None
    status_message: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BroadcastAlertRecipients(BaseModel):
    broadcast_alert_id: int
    farmer_id: int
    is_read: Optional[Union[int, float]]=None
    read_at_dt: Optional[Any]=None


class ReadBroadcastAlertRecipients(BaseModel):
    broadcast_alert_id: int
    farmer_id: int
    is_read: Optional[Union[int, float]]=None
    read_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BroadcastAlerts(BaseModel):
    officer_id: int
    title: str
    message: str
    animation_key: Optional[str]=None
    target_region: Optional[str]=None
    sent_at_dt: Optional[Any]=None


class ReadBroadcastAlerts(BaseModel):
    officer_id: int
    title: str
    message: str
    animation_key: Optional[str]=None
    target_region: Optional[str]=None
    sent_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ChatMessages(BaseModel):
    session_id: int
    role: str
    content: str
    agent_type: Optional[str]=None
    animation_key: Optional[str]=None
    voice_audio_url: Optional[str]=None
    sent_at_dt: Optional[Any]=None


class ReadChatMessages(BaseModel):
    session_id: int
    role: str
    content: str
    agent_type: Optional[str]=None
    animation_key: Optional[str]=None
    voice_audio_url: Optional[str]=None
    sent_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ChatSessions(BaseModel):
    farmer_id: int
    agent_type: Optional[str]=None
    messages: Optional[str]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None


class ReadChatSessions(BaseModel):
    farmer_id: int
    agent_type: Optional[str]=None
    messages: Optional[str]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ClimateReadings(BaseModel):
    plot_id: int
    temperature_celsius: Optional[float]=None
    humidity_percent: Optional[float]=None
    rainfall_mm: Optional[float]=None
    forecast_icon_key: Optional[str]=None
    heat_stress_flag: Optional[Union[int, float]]=None
    frost_risk_flag: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[Any]=None


class ReadClimateReadings(BaseModel):
    plot_id: int
    temperature_celsius: Optional[float]=None
    humidity_percent: Optional[float]=None
    rainfall_mm: Optional[float]=None
    forecast_icon_key: Optional[str]=None
    heat_stress_flag: Optional[Union[int, float]]=None
    frost_risk_flag: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FarmPlots(BaseModel):
    farmer_id: int
    plot_name: str
    area_acres: Optional[float]=None
    crop_type: Optional[str]=None
    sowing_date_dt: Optional[Any]=None
    location_polygon: Optional[str]=None
    soil_type: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadFarmPlots(BaseModel):
    farmer_id: int
    plot_name: str
    area_acres: Optional[float]=None
    crop_type: Optional[str]=None
    sowing_date_dt: Optional[Any]=None
    location_polygon: Optional[str]=None
    soil_type: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Farmers(BaseModel):
    user_id: int
    name: str
    phone_number: Optional[str]=None
    preferred_language: Optional[str]=None
    location_coordinates: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadFarmers(BaseModel):
    user_id: int
    name: str
    phone_number: Optional[str]=None
    preferred_language: Optional[str]=None
    location_coordinates: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FieldOfficers(BaseModel):
    user_id: int
    name: str
    phone_number: Optional[str]=None
    assigned_region: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadFieldOfficers(BaseModel):
    user_id: int
    name: str
    phone_number: Optional[str]=None
    assigned_region: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class IrrigationSchedules(BaseModel):
    plot_id: int
    farmer_id: int
    schedule_date: str
    recommended_volume_liters: Optional[float]=None
    weather_icon_key: Optional[str]=None
    is_reminder_set: Optional[Union[int, float]]=None
    reminder_sent_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadIrrigationSchedules(BaseModel):
    plot_id: int
    farmer_id: int
    schedule_date: str
    recommended_volume_liters: Optional[float]=None
    weather_icon_key: Optional[str]=None
    is_reminder_set: Optional[Union[int, float]]=None
    reminder_sent_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NdviReadings(BaseModel):
    plot_id: int
    ndvi_value: float
    health_band: Optional[str]=None
    color_overlay_key: Optional[str]=None
    recorded_at_dt: Optional[Any]=None


class ReadNdviReadings(BaseModel):
    plot_id: int
    ndvi_value: float
    health_band: Optional[str]=None
    color_overlay_key: Optional[str]=None
    recorded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NotificationPreferences(BaseModel):
    farmer_id: int
    pest_alerts_enabled: Optional[Union[int, float]]=None
    climate_alerts_enabled: Optional[Union[int, float]]=None
    ndvi_alerts_enabled: Optional[Union[int, float]]=None
    crop_health_alerts_enabled: Optional[Union[int, float]]=None
    irrigation_alerts_enabled: Optional[Union[int, float]]=None
    push_notifications_enabled: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None


class ReadNotificationPreferences(BaseModel):
    farmer_id: int
    pest_alerts_enabled: Optional[Union[int, float]]=None
    climate_alerts_enabled: Optional[Union[int, float]]=None
    ndvi_alerts_enabled: Optional[Union[int, float]]=None
    crop_health_alerts_enabled: Optional[Union[int, float]]=None
    irrigation_alerts_enabled: Optional[Union[int, float]]=None
    push_notifications_enabled: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PestDetections(BaseModel):
    plot_id: int
    pest_name: Optional[str]=None
    severity_level: Optional[Union[int, float]]=None
    detection_confidence: Optional[float]=None
    recommended_treatment: Optional[str]=None
    animation_key: Optional[str]=None
    detected_at_dt: Optional[Any]=None


class ReadPestDetections(BaseModel):
    plot_id: int
    pest_name: Optional[str]=None
    severity_level: Optional[Union[int, float]]=None
    detection_confidence: Optional[float]=None
    recommended_treatment: Optional[str]=None
    animation_key: Optional[str]=None
    detected_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SeasonalInsights(BaseModel):
    farmer_id: int
    plot_id: int
    insight_month: int
    insight_year: int
    pest_alert_count: Optional[Union[int, float]]=None
    irrigation_event_count: Optional[Union[int, float]]=None
    avg_ndvi_value: Optional[float]=None
    avg_temperature_celsius: Optional[float]=None
    summary_animation_key: Optional[str]=None
    generated_at_dt: Optional[Any]=None


class ReadSeasonalInsights(BaseModel):
    farmer_id: int
    plot_id: int
    insight_month: int
    insight_year: int
    pest_alert_count: Optional[Union[int, float]]=None
    irrigation_event_count: Optional[Union[int, float]]=None
    avg_ndvi_value: Optional[float]=None
    avg_temperature_celsius: Optional[float]=None
    summary_animation_key: Optional[str]=None
    generated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class VoiceInputs(BaseModel):
    session_id: int
    farmer_id: int
    audio_url: Optional[str]=None
    transcribed_text: Optional[str]=None
    detected_language: Optional[str]=None
    recorded_at_dt: Optional[Any]=None


class ReadVoiceInputs(BaseModel):
    session_id: int
    farmer_id: int
    audio_url: Optional[str]=None
    transcribed_text: Optional[str]=None
    detected_language: Optional[str]=None
    recorded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostAgentAlerts(BaseModel):
    plot_id: Union[int, float] = Field(...)
    agent_type: str = Field(..., max_length=20)
    severity_level: Optional[Union[int, float]]=None
    alert_message: str = Field(..., max_length=100)
    animation_key: Optional[str]=None
    recommended_action: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    triggered_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBroadcastAlerts(BaseModel):
    officer_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    message: str = Field(..., max_length=100)
    animation_key: Optional[str]=None
    target_region: Optional[str]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFarmPlots(BaseModel):
    farmer_id: int = Field(...)
    plot_name: str = Field(..., max_length=100)
    area_acres: Optional[Any]=None
    crop_type: Optional[str]=None
    sowing_date_dt: Optional[str]=None
    location_polygon: Optional[str]=None
    soil_type: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFarmers(BaseModel):
    user_id: int = Field(...)
    name: str = Field(..., max_length=100)
    phone_number: Optional[str]=None
    preferred_language: Optional[str]=None
    location_coordinates: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFarmersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    name: str = Field(..., max_length=100)
    phone_number: Optional[str]=None
    preferred_language: Optional[str]=None
    location_coordinates: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFieldOfficers(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    phone_number: Optional[str]=None
    assigned_region: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPestDetections(BaseModel):
    plot_id: Union[int, float] = Field(...)
    pest_name: Optional[str]=None
    severity_level: Optional[Union[int, float]]=None
    detection_confidence: Optional[Any]=None
    recommended_treatment: Optional[str]=None
    animation_key: Optional[str]=None
    detected_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSeasonalInsights(BaseModel):
    farmer_id: Union[int, float] = Field(...)
    plot_id: Union[int, float] = Field(...)
    insight_month: Union[int, float] = Field(...)
    insight_year: Union[int, float] = Field(...)
    pest_alert_count: Optional[Union[int, float]]=None
    irrigation_event_count: Optional[Union[int, float]]=None
    avg_ndvi_value: Optional[Any]=None
    avg_temperature_celsius: Optional[Any]=None
    summary_animation_key: Optional[str]=None
    generated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSeasonalInsightsId(BaseModel):
    id: str = Field(..., max_length=100)
    farmer_id: Union[int, float] = Field(...)
    plot_id: Union[int, float] = Field(...)
    insight_month: Union[int, float] = Field(...)
    insight_year: Union[int, float] = Field(...)
    pest_alert_count: Optional[Union[int, float]]=None
    irrigation_event_count: Optional[Union[int, float]]=None
    avg_ndvi_value: Optional[Any]=None
    avg_temperature_celsius: Optional[Any]=None
    summary_animation_key: Optional[str]=None
    generated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotificationPreferences(BaseModel):
    farmer_id: Union[int, float] = Field(...)
    pest_alerts_enabled: Optional[Union[int, float]]=None
    climate_alerts_enabled: Optional[Union[int, float]]=None
    ndvi_alerts_enabled: Optional[Union[int, float]]=None
    crop_health_alerts_enabled: Optional[Union[int, float]]=None
    irrigation_alerts_enabled: Optional[Union[int, float]]=None
    push_notifications_enabled: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationPreferencesId(BaseModel):
    id: str = Field(..., max_length=100)
    farmer_id: Union[int, float] = Field(...)
    pest_alerts_enabled: Optional[Union[int, float]]=None
    climate_alerts_enabled: Optional[Union[int, float]]=None
    ndvi_alerts_enabled: Optional[Union[int, float]]=None
    crop_health_alerts_enabled: Optional[Union[int, float]]=None
    irrigation_alerts_enabled: Optional[Union[int, float]]=None
    push_notifications_enabled: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChatMessages(BaseModel):
    session_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=20)
    content: str = Field(..., max_length=100)
    agent_type: Optional[str]=None
    animation_key: Optional[str]=None
    voice_audio_url: Optional[str]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChatMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=20)
    content: str = Field(..., max_length=100)
    agent_type: Optional[str]=None
    animation_key: Optional[str]=None
    voice_audio_url: Optional[str]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostVoiceInputs(BaseModel):
    session_id: Union[int, float] = Field(...)
    farmer_id: Union[int, float] = Field(...)
    audio_url: Optional[str]=None
    transcribed_text: Optional[str]=None
    detected_language: Optional[str]=None
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVoiceInputsId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    farmer_id: Union[int, float] = Field(...)
    audio_url: Optional[str]=None
    transcribed_text: Optional[str]=None
    detected_language: Optional[str]=None
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChatSessions(BaseModel):
    farmer_id: Union[int, float] = Field(...)
    agent_type: Optional[str]=None
    messages: Optional[str]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChatSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    farmer_id: Union[int, float] = Field(...)
    agent_type: Optional[str]=None
    messages: Optional[str]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPestDetectionsId(BaseModel):
    id: str = Field(..., max_length=100)
    plot_id: Union[int, float] = Field(...)
    pest_name: Optional[str]=None
    severity_level: Optional[Union[int, float]]=None
    detection_confidence: Optional[Any]=None
    recommended_treatment: Optional[str]=None
    animation_key: Optional[str]=None
    detected_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostIrrigationSchedules(BaseModel):
    plot_id: Union[int, float] = Field(...)
    farmer_id: Union[int, float] = Field(...)
    schedule_date: str = Field(..., max_length=100)
    recommended_volume_liters: Optional[Any]=None
    weather_icon_key: Optional[str]=None
    is_reminder_set: Optional[Union[int, float]]=None
    reminder_sent_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutIrrigationSchedulesId(BaseModel):
    id: str = Field(..., max_length=100)
    plot_id: Union[int, float] = Field(...)
    farmer_id: Union[int, float] = Field(...)
    schedule_date: str = Field(..., max_length=100)
    recommended_volume_liters: Optional[Any]=None
    weather_icon_key: Optional[str]=None
    is_reminder_set: Optional[Union[int, float]]=None
    reminder_sent_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBroadcastAlertRecipients(BaseModel):
    broadcast_alert_id: Union[int, float] = Field(...)
    farmer_id: Union[int, float] = Field(...)
    is_read: Optional[Union[int, float]]=None
    read_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBroadcastAlertRecipientsId(BaseModel):
    id: str = Field(..., max_length=100)
    broadcast_alert_id: Union[int, float] = Field(...)
    farmer_id: Union[int, float] = Field(...)
    is_read: Optional[Union[int, float]]=None
    read_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAgentStatus(BaseModel):
    agent_type: str = Field(..., max_length=20)
    is_active: Optional[Union[int, float]]=None
    last_response_dt: Optional[str]=None
    last_alert_dt: Optional[str]=None
    status_message: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAgentStatusId(BaseModel):
    id: str = Field(..., max_length=100)
    agent_type: str = Field(..., max_length=20)
    is_active: Optional[Union[int, float]]=None
    last_response_dt: Optional[str]=None
    last_alert_dt: Optional[str]=None
    status_message: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNdviReadings(BaseModel):
    plot_id: Union[int, float] = Field(...)
    ndvi_value: Any = Field(...)
    health_band: Optional[str]=None
    color_overlay_key: Optional[str]=None
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNdviReadingsId(BaseModel):
    id: str = Field(..., max_length=100)
    plot_id: Union[int, float] = Field(...)
    ndvi_value: Any = Field(...)
    health_band: Optional[str]=None
    color_overlay_key: Optional[str]=None
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFarmPlotsId(BaseModel):
    id: str = Field(..., max_length=100)
    farmer_id: Union[int, float] = Field(...)
    plot_name: str = Field(..., max_length=100)
    area_acres: Optional[Any]=None
    crop_type: Optional[str]=None
    sowing_date_dt: Optional[str]=None
    location_polygon: Optional[str]=None
    soil_type: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFieldOfficersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    phone_number: Optional[str]=None
    assigned_region: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAgentAlertsId(BaseModel):
    id: str = Field(..., max_length=100)
    plot_id: Union[int, float] = Field(...)
    agent_type: str = Field(..., max_length=20)
    severity_level: Optional[Union[int, float]]=None
    alert_message: str = Field(..., max_length=100)
    animation_key: Optional[str]=None
    recommended_action: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    triggered_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostClimateReadings(BaseModel):
    plot_id: Union[int, float] = Field(...)
    temperature_celsius: Optional[Any]=None
    humidity_percent: Optional[Any]=None
    rainfall_mm: Optional[Any]=None
    forecast_icon_key: Optional[str]=None
    heat_stress_flag: Optional[Union[int, float]]=None
    frost_risk_flag: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutClimateReadingsId(BaseModel):
    id: str = Field(..., max_length=100)
    plot_id: Union[int, float] = Field(...)
    temperature_celsius: Optional[Any]=None
    humidity_percent: Optional[Any]=None
    rainfall_mm: Optional[Any]=None
    forecast_icon_key: Optional[str]=None
    heat_stress_flag: Optional[Union[int, float]]=None
    frost_risk_flag: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutBroadcastAlertsId(BaseModel):
    id: str = Field(..., max_length=100)
    officer_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    message: str = Field(..., max_length=100)
    animation_key: Optional[str]=None
    target_region: Optional[str]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetSeasonalInsightsIdQueryParams(BaseModel):
    """Query parameter validation for get_seasonal_insights_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAgentAlertsIdQueryParams(BaseModel):
    """Query parameter validation for get_agent_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBroadcastAlertsIdQueryParams(BaseModel):
    """Query parameter validation for get_broadcast_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFarmPlotsIdQueryParams(BaseModel):
    """Query parameter validation for get_farm_plots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFarmersIdQueryParams(BaseModel):
    """Query parameter validation for get_farmers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPestDetectionsIdQueryParams(BaseModel):
    """Query parameter validation for get_pest_detections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSeasonalInsightsIdQueryParams(BaseModel):
    """Query parameter validation for delete_seasonal_insights_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_notification_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_notification_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVoiceInputsIdQueryParams(BaseModel):
    """Query parameter validation for get_voice_inputs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVoiceInputsIdQueryParams(BaseModel):
    """Query parameter validation for delete_voice_inputs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChatSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_chat_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChatSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_chat_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePestDetectionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_pest_detections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetIrrigationSchedulesIdQueryParams(BaseModel):
    """Query parameter validation for get_irrigation_schedules_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteIrrigationSchedulesIdQueryParams(BaseModel):
    """Query parameter validation for delete_irrigation_schedules_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBroadcastAlertRecipientsIdQueryParams(BaseModel):
    """Query parameter validation for get_broadcast_alert_recipients_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetClimateReadingsIdQueryParams(BaseModel):
    """Query parameter validation for get_climate_readings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAgentStatusIdQueryParams(BaseModel):
    """Query parameter validation for get_agent_status_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAgentStatusIdQueryParams(BaseModel):
    """Query parameter validation for delete_agent_status_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFarmersIdQueryParams(BaseModel):
    """Query parameter validation for delete_farmers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBroadcastAlertRecipientsIdQueryParams(BaseModel):
    """Query parameter validation for delete_broadcast_alert_recipients_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFieldOfficersIdQueryParams(BaseModel):
    """Query parameter validation for get_field_officers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNdviReadingsIdQueryParams(BaseModel):
    """Query parameter validation for get_ndvi_readings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNdviReadingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_ndvi_readings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFarmPlotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_farm_plots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAgentAlertsIdQueryParams(BaseModel):
    """Query parameter validation for delete_agent_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFieldOfficersIdQueryParams(BaseModel):
    """Query parameter validation for delete_field_officers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteClimateReadingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_climate_readings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBroadcastAlertsIdQueryParams(BaseModel):
    """Query parameter validation for delete_broadcast_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
