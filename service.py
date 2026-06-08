from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_seasonal_insights(
    request: Request,
    db: Session,
):

    query = db.query(models.SeasonalInsights)

    seasonal_insights_all = query.all()
    seasonal_insights_all = (
        [new_data.to_dict() for new_data in seasonal_insights_all]
        if seasonal_insights_all
        else seasonal_insights_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"seasonal_insights_all": seasonal_insights_all},
    }
    return res


async def get_seasonal_insights_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SeasonalInsights)
    query = query.filter(and_(models.SeasonalInsights.id == id))

    seasonal_insights_one = query.first()

    seasonal_insights_one = (
        (
            seasonal_insights_one.to_dict()
            if hasattr(seasonal_insights_one, "to_dict")
            else vars(seasonal_insights_one)
        )
        if seasonal_insights_one
        else seasonal_insights_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"seasonal_insights_one": seasonal_insights_one},
    }
    return res


async def get_chat_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.ChatMessages)

    chat_messages_all = query.all()
    chat_messages_all = (
        [new_data.to_dict() for new_data in chat_messages_all]
        if chat_messages_all
        else chat_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_all": chat_messages_all},
    }
    return res


async def get_agent_alerts(
    request: Request,
    db: Session,
):

    query = db.query(models.AgentAlerts)

    agent_alerts_all = query.all()
    agent_alerts_all = (
        [new_data.to_dict() for new_data in agent_alerts_all]
        if agent_alerts_all
        else agent_alerts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agent_alerts_all": agent_alerts_all},
    }
    return res


async def get_agent_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AgentAlerts)
    query = query.filter(and_(models.AgentAlerts.id == id))

    agent_alerts_one = query.first()

    agent_alerts_one = (
        (
            agent_alerts_one.to_dict()
            if hasattr(agent_alerts_one, "to_dict")
            else vars(agent_alerts_one)
        )
        if agent_alerts_one
        else agent_alerts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agent_alerts_one": agent_alerts_one},
    }
    return res


async def post_agent_alerts(
    request: Request,
    db: Session,
    raw_data: schemas.PostAgentAlerts,
):
    plot_id: Union[int, float] = raw_data.plot_id
    agent_type: str = raw_data.agent_type
    severity_level: Union[int, float] = raw_data.severity_level
    alert_message: str = raw_data.alert_message
    animation_key: str = raw_data.animation_key
    recommended_action: str = raw_data.recommended_action
    is_read: Union[int, float] = raw_data.is_read
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "plot_id": plot_id,
        "agent_type": agent_type,
        "alert_message": alert_message,
        "animation_key": animation_key,
        "severity_level": severity_level,
        "triggered_at_dt": triggered_at_dt,
        "recommended_action": recommended_action,
    }
    new_agent_alerts = models.AgentAlerts(**record_to_be_added)
    db.add(new_agent_alerts)
    db.commit()
    db.refresh(new_agent_alerts)
    agent_alerts_inserted_record = new_agent_alerts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agent_alerts_inserted_record": agent_alerts_inserted_record},
    }
    return res


async def get_broadcast_alerts(
    request: Request,
    db: Session,
):

    query = db.query(models.BroadcastAlerts)

    broadcast_alerts_all = query.all()
    broadcast_alerts_all = (
        [new_data.to_dict() for new_data in broadcast_alerts_all]
        if broadcast_alerts_all
        else broadcast_alerts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"broadcast_alerts_all": broadcast_alerts_all},
    }
    return res


async def get_broadcast_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BroadcastAlerts)
    query = query.filter(and_(models.BroadcastAlerts.id == id))

    broadcast_alerts_one = query.first()

    broadcast_alerts_one = (
        (
            broadcast_alerts_one.to_dict()
            if hasattr(broadcast_alerts_one, "to_dict")
            else vars(broadcast_alerts_one)
        )
        if broadcast_alerts_one
        else broadcast_alerts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"broadcast_alerts_one": broadcast_alerts_one},
    }
    return res


async def post_broadcast_alerts(
    request: Request,
    db: Session,
    raw_data: schemas.PostBroadcastAlerts,
):
    officer_id: Union[int, float] = raw_data.officer_id
    title: str = raw_data.title
    message: str = raw_data.message
    animation_key: str = raw_data.animation_key
    target_region: str = raw_data.target_region
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    record_to_be_added = {
        "title": title,
        "message": message,
        "officer_id": officer_id,
        "sent_at_dt": sent_at_dt,
        "animation_key": animation_key,
        "target_region": target_region,
    }
    new_broadcast_alerts = models.BroadcastAlerts(**record_to_be_added)
    db.add(new_broadcast_alerts)
    db.commit()
    db.refresh(new_broadcast_alerts)
    broadcast_alerts_inserted_record = new_broadcast_alerts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"broadcast_alerts_inserted_record": broadcast_alerts_inserted_record},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """4V2LxJKADpkhShuM1PYMLZWQqSqfVERgfU2bhuKnKzo="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_farm_plots(
    request: Request,
    db: Session,
):

    query = db.query(models.FarmPlots)

    farm_plots_all = query.all()
    farm_plots_all = (
        [new_data.to_dict() for new_data in farm_plots_all]
        if farm_plots_all
        else farm_plots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farm_plots_all": farm_plots_all},
    }
    return res


async def get_farm_plots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FarmPlots)
    query = query.filter(and_(models.FarmPlots.id == id))

    farm_plots_one = query.first()

    farm_plots_one = (
        (
            farm_plots_one.to_dict()
            if hasattr(farm_plots_one, "to_dict")
            else vars(farm_plots_one)
        )
        if farm_plots_one
        else farm_plots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farm_plots_one": farm_plots_one},
    }
    return res


async def post_farm_plots(
    request: Request,
    db: Session,
    raw_data: schemas.PostFarmPlots,
):
    farmer_id: Union[int, float] = raw_data.farmer_id
    plot_name: str = raw_data.plot_name
    area_acres: float = raw_data.area_acres
    crop_type: str = raw_data.crop_type
    sowing_date_dt: str = convert_to_datetime(raw_data.sowing_date_dt)
    location_polygon: str = raw_data.location_polygon
    soil_type: str = raw_data.soil_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "crop_type": crop_type,
        "farmer_id": farmer_id,
        "plot_name": plot_name,
        "soil_type": soil_type,
        "area_acres": area_acres,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "sowing_date_dt": sowing_date_dt,
        "location_polygon": location_polygon,
    }
    new_farm_plots = models.FarmPlots(**record_to_be_added)
    db.add(new_farm_plots)
    db.commit()
    db.refresh(new_farm_plots)
    farm_plots_inserted_record = new_farm_plots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farm_plots_inserted_record": farm_plots_inserted_record},
    }
    return res


async def get_farmers(
    request: Request,
    db: Session,
):

    query = db.query(models.Farmers)

    farmers_all = query.all()
    farmers_all = (
        [new_data.to_dict() for new_data in farmers_all] if farmers_all else farmers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farmers_all": farmers_all},
    }
    return res


async def get_farmers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Farmers)
    query = query.filter(and_(models.Farmers.id == id))

    farmers_one = query.first()

    farmers_one = (
        (
            farmers_one.to_dict()
            if hasattr(farmers_one, "to_dict")
            else vars(farmers_one)
        )
        if farmers_one
        else farmers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farmers_one": farmers_one},
    }
    return res


async def post_farmers(
    request: Request,
    db: Session,
    raw_data: schemas.PostFarmers,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone_number: str = raw_data.phone_number
    preferred_language: str = raw_data.preferred_language
    location_coordinates: str = raw_data.location_coordinates
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "phone_number": phone_number,
        "created_at_dt": created_at_dt,
        "preferred_language": preferred_language,
        "location_coordinates": location_coordinates,
    }
    new_farmers = models.Farmers(**record_to_be_added)
    db.add(new_farmers)
    db.commit()
    db.refresh(new_farmers)
    farmers_inserted_record = new_farmers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farmers_inserted_record": farmers_inserted_record},
    }
    return res


async def put_farmers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFarmersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone_number: str = raw_data.phone_number
    preferred_language: str = raw_data.preferred_language
    location_coordinates: str = raw_data.location_coordinates
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Farmers)
    query = query.filter(and_(models.Farmers.id == id))
    farmers_edited_record = query.first()

    if farmers_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "phone_number": phone_number,
            "created_at_dt": created_at_dt,
            "preferred_language": preferred_language,
            "location_coordinates": location_coordinates,
        }.items():
            setattr(farmers_edited_record, key, value)

        db.commit()

        db.refresh(farmers_edited_record)

        farmers_edited_record = (
            farmers_edited_record.to_dict()
            if hasattr(farmers_edited_record, "to_dict")
            else vars(farmers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farmers_edited_record": farmers_edited_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_field_officers(
    request: Request,
    db: Session,
    raw_data: schemas.PostFieldOfficers,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone_number: str = raw_data.phone_number
    assigned_region: str = raw_data.assigned_region
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "phone_number": phone_number,
        "created_at_dt": created_at_dt,
        "assigned_region": assigned_region,
    }
    new_field_officers = models.FieldOfficers(**record_to_be_added)
    db.add(new_field_officers)
    db.commit()
    db.refresh(new_field_officers)
    field_officers_inserted_record = new_field_officers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"field_officers_inserted_record": field_officers_inserted_record},
    }
    return res


async def get_notification_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.NotificationPreferences)

    notification_preferences_all = query.all()
    notification_preferences_all = (
        [new_data.to_dict() for new_data in notification_preferences_all]
        if notification_preferences_all
        else notification_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_all": notification_preferences_all},
    }
    return res


async def get_pest_detections(
    request: Request,
    db: Session,
):

    query = db.query(models.PestDetections)

    pest_detections_all = query.all()
    pest_detections_all = (
        [new_data.to_dict() for new_data in pest_detections_all]
        if pest_detections_all
        else pest_detections_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pest_detections_all": pest_detections_all},
    }
    return res


async def get_pest_detections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PestDetections)
    query = query.filter(and_(models.PestDetections.id == id))

    pest_detections_one = query.first()

    pest_detections_one = (
        (
            pest_detections_one.to_dict()
            if hasattr(pest_detections_one, "to_dict")
            else vars(pest_detections_one)
        )
        if pest_detections_one
        else pest_detections_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pest_detections_one": pest_detections_one},
    }
    return res


async def post_pest_detections(
    request: Request,
    db: Session,
    raw_data: schemas.PostPestDetections,
):
    plot_id: Union[int, float] = raw_data.plot_id
    pest_name: str = raw_data.pest_name
    severity_level: Union[int, float] = raw_data.severity_level
    detection_confidence: float = raw_data.detection_confidence
    recommended_treatment: str = raw_data.recommended_treatment
    animation_key: str = raw_data.animation_key
    detected_at_dt: str = convert_to_datetime(raw_data.detected_at_dt)

    record_to_be_added = {
        "plot_id": plot_id,
        "pest_name": pest_name,
        "animation_key": animation_key,
        "detected_at_dt": detected_at_dt,
        "severity_level": severity_level,
        "detection_confidence": detection_confidence,
        "recommended_treatment": recommended_treatment,
    }
    new_pest_detections = models.PestDetections(**record_to_be_added)
    db.add(new_pest_detections)
    db.commit()
    db.refresh(new_pest_detections)
    pest_detections_inserted_record = new_pest_detections.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pest_detections_inserted_record": pest_detections_inserted_record},
    }
    return res


async def get_irrigation_schedules(
    request: Request,
    db: Session,
):

    query = db.query(models.IrrigationSchedules)

    irrigation_schedules_all = query.all()
    irrigation_schedules_all = (
        [new_data.to_dict() for new_data in irrigation_schedules_all]
        if irrigation_schedules_all
        else irrigation_schedules_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"irrigation_schedules_all": irrigation_schedules_all},
    }
    return res


async def post_seasonal_insights(
    request: Request,
    db: Session,
    raw_data: schemas.PostSeasonalInsights,
):
    farmer_id: Union[int, float] = raw_data.farmer_id
    plot_id: Union[int, float] = raw_data.plot_id
    insight_month: Union[int, float] = raw_data.insight_month
    insight_year: Union[int, float] = raw_data.insight_year
    pest_alert_count: Union[int, float] = raw_data.pest_alert_count
    irrigation_event_count: Union[int, float] = raw_data.irrigation_event_count
    avg_ndvi_value: float = raw_data.avg_ndvi_value
    avg_temperature_celsius: float = raw_data.avg_temperature_celsius
    summary_animation_key: str = raw_data.summary_animation_key
    generated_at_dt: str = convert_to_datetime(raw_data.generated_at_dt)

    record_to_be_added = {
        "plot_id": plot_id,
        "farmer_id": farmer_id,
        "insight_year": insight_year,
        "insight_month": insight_month,
        "avg_ndvi_value": avg_ndvi_value,
        "generated_at_dt": generated_at_dt,
        "pest_alert_count": pest_alert_count,
        "summary_animation_key": summary_animation_key,
        "irrigation_event_count": irrigation_event_count,
        "avg_temperature_celsius": avg_temperature_celsius,
    }
    new_seasonal_insights = models.SeasonalInsights(**record_to_be_added)
    db.add(new_seasonal_insights)
    db.commit()
    db.refresh(new_seasonal_insights)
    seasonal_insights_inserted_record = new_seasonal_insights.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "seasonal_insights_inserted_record": seasonal_insights_inserted_record
        },
    }
    return res


async def put_seasonal_insights_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSeasonalInsightsId,
):
    id: str = raw_data.id
    farmer_id: Union[int, float] = raw_data.farmer_id
    plot_id: Union[int, float] = raw_data.plot_id
    insight_month: Union[int, float] = raw_data.insight_month
    insight_year: Union[int, float] = raw_data.insight_year
    pest_alert_count: Union[int, float] = raw_data.pest_alert_count
    irrigation_event_count: Union[int, float] = raw_data.irrigation_event_count
    avg_ndvi_value: float = raw_data.avg_ndvi_value
    avg_temperature_celsius: float = raw_data.avg_temperature_celsius
    summary_animation_key: str = raw_data.summary_animation_key
    generated_at_dt: str = convert_to_datetime(raw_data.generated_at_dt)

    query = db.query(models.SeasonalInsights)
    query = query.filter(and_(models.SeasonalInsights.id == id))
    seasonal_insights_edited_record = query.first()

    if seasonal_insights_edited_record:
        for key, value in {
            "id": id,
            "plot_id": plot_id,
            "farmer_id": farmer_id,
            "insight_year": insight_year,
            "insight_month": insight_month,
            "avg_ndvi_value": avg_ndvi_value,
            "generated_at_dt": generated_at_dt,
            "pest_alert_count": pest_alert_count,
            "summary_animation_key": summary_animation_key,
            "irrigation_event_count": irrigation_event_count,
            "avg_temperature_celsius": avg_temperature_celsius,
        }.items():
            setattr(seasonal_insights_edited_record, key, value)

        db.commit()

        db.refresh(seasonal_insights_edited_record)

        seasonal_insights_edited_record = (
            seasonal_insights_edited_record.to_dict()
            if hasattr(seasonal_insights_edited_record, "to_dict")
            else vars(seasonal_insights_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"seasonal_insights_edited_record": seasonal_insights_edited_record},
    }
    return res


async def delete_seasonal_insights_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SeasonalInsights)
    query = query.filter(and_(models.SeasonalInsights.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        seasonal_insights_deleted = record_to_delete.to_dict()
    else:
        seasonal_insights_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"seasonal_insights_deleted": seasonal_insights_deleted},
    }
    return res


async def get_climate_readings(
    request: Request,
    db: Session,
):

    query = db.query(models.ClimateReadings)

    climate_readings_all = query.all()
    climate_readings_all = (
        [new_data.to_dict() for new_data in climate_readings_all]
        if climate_readings_all
        else climate_readings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"climate_readings_all": climate_readings_all},
    }
    return res


async def get_notification_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))

    notification_preferences_one = query.first()

    notification_preferences_one = (
        (
            notification_preferences_one.to_dict()
            if hasattr(notification_preferences_one, "to_dict")
            else vars(notification_preferences_one)
        )
        if notification_preferences_one
        else notification_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_one": notification_preferences_one},
    }
    return res


async def post_notification_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotificationPreferences,
):
    farmer_id: Union[int, float] = raw_data.farmer_id
    pest_alerts_enabled: Union[int, float] = raw_data.pest_alerts_enabled
    climate_alerts_enabled: Union[int, float] = raw_data.climate_alerts_enabled
    ndvi_alerts_enabled: Union[int, float] = raw_data.ndvi_alerts_enabled
    crop_health_alerts_enabled: Union[int, float] = raw_data.crop_health_alerts_enabled
    irrigation_alerts_enabled: Union[int, float] = raw_data.irrigation_alerts_enabled
    push_notifications_enabled: Union[int, float] = raw_data.push_notifications_enabled
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "farmer_id": farmer_id,
        "updated_at_dt": updated_at_dt,
        "ndvi_alerts_enabled": ndvi_alerts_enabled,
        "pest_alerts_enabled": pest_alerts_enabled,
        "climate_alerts_enabled": climate_alerts_enabled,
        "irrigation_alerts_enabled": irrigation_alerts_enabled,
        "crop_health_alerts_enabled": crop_health_alerts_enabled,
        "push_notifications_enabled": push_notifications_enabled,
    }
    new_notification_preferences = models.NotificationPreferences(**record_to_be_added)
    db.add(new_notification_preferences)
    db.commit()
    db.refresh(new_notification_preferences)
    notification_preferences_inserted_record = new_notification_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_preferences_inserted_record": notification_preferences_inserted_record
        },
    }
    return res


async def put_notification_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationPreferencesId,
):
    id: str = raw_data.id
    farmer_id: Union[int, float] = raw_data.farmer_id
    pest_alerts_enabled: Union[int, float] = raw_data.pest_alerts_enabled
    climate_alerts_enabled: Union[int, float] = raw_data.climate_alerts_enabled
    ndvi_alerts_enabled: Union[int, float] = raw_data.ndvi_alerts_enabled
    crop_health_alerts_enabled: Union[int, float] = raw_data.crop_health_alerts_enabled
    irrigation_alerts_enabled: Union[int, float] = raw_data.irrigation_alerts_enabled
    push_notifications_enabled: Union[int, float] = raw_data.push_notifications_enabled
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))
    notification_preferences_edited_record = query.first()

    if notification_preferences_edited_record:
        for key, value in {
            "id": id,
            "farmer_id": farmer_id,
            "updated_at_dt": updated_at_dt,
            "ndvi_alerts_enabled": ndvi_alerts_enabled,
            "pest_alerts_enabled": pest_alerts_enabled,
            "climate_alerts_enabled": climate_alerts_enabled,
            "irrigation_alerts_enabled": irrigation_alerts_enabled,
            "crop_health_alerts_enabled": crop_health_alerts_enabled,
            "push_notifications_enabled": push_notifications_enabled,
        }.items():
            setattr(notification_preferences_edited_record, key, value)

        db.commit()

        db.refresh(notification_preferences_edited_record)

        notification_preferences_edited_record = (
            notification_preferences_edited_record.to_dict()
            if hasattr(notification_preferences_edited_record, "to_dict")
            else vars(notification_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_preferences_edited_record": notification_preferences_edited_record
        },
    }
    return res


async def delete_notification_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notification_preferences_deleted = record_to_delete.to_dict()
    else:
        notification_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_deleted": notification_preferences_deleted},
    }
    return res


async def get_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    chat_messages_one = query.first()

    chat_messages_one = (
        (
            chat_messages_one.to_dict()
            if hasattr(chat_messages_one, "to_dict")
            else vars(chat_messages_one)
        )
        if chat_messages_one
        else chat_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_one": chat_messages_one},
    }
    return res


async def post_chat_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostChatMessages,
):
    session_id: Union[int, float] = raw_data.session_id
    role: str = raw_data.role
    content: str = raw_data.content
    agent_type: str = raw_data.agent_type
    animation_key: str = raw_data.animation_key
    voice_audio_url: str = raw_data.voice_audio_url
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    record_to_be_added = {
        "role": role,
        "content": content,
        "agent_type": agent_type,
        "sent_at_dt": sent_at_dt,
        "session_id": session_id,
        "animation_key": animation_key,
        "voice_audio_url": voice_audio_url,
    }
    new_chat_messages = models.ChatMessages(**record_to_be_added)
    db.add(new_chat_messages)
    db.commit()
    db.refresh(new_chat_messages)
    chat_messages_inserted_record = new_chat_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_inserted_record": chat_messages_inserted_record},
    }
    return res


async def put_chat_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChatMessagesId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    role: str = raw_data.role
    content: str = raw_data.content
    agent_type: str = raw_data.agent_type
    animation_key: str = raw_data.animation_key
    voice_audio_url: str = raw_data.voice_audio_url
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))
    chat_messages_edited_record = query.first()

    if chat_messages_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "content": content,
            "agent_type": agent_type,
            "sent_at_dt": sent_at_dt,
            "session_id": session_id,
            "animation_key": animation_key,
            "voice_audio_url": voice_audio_url,
        }.items():
            setattr(chat_messages_edited_record, key, value)

        db.commit()

        db.refresh(chat_messages_edited_record)

        chat_messages_edited_record = (
            chat_messages_edited_record.to_dict()
            if hasattr(chat_messages_edited_record, "to_dict")
            else vars(chat_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_edited_record": chat_messages_edited_record},
    }
    return res


async def delete_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chat_messages_deleted = record_to_delete.to_dict()
    else:
        chat_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_deleted": chat_messages_deleted},
    }
    return res


async def get_voice_inputs(
    request: Request,
    db: Session,
):

    query = db.query(models.VoiceInputs)

    voice_inputs_all = query.all()
    voice_inputs_all = (
        [new_data.to_dict() for new_data in voice_inputs_all]
        if voice_inputs_all
        else voice_inputs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voice_inputs_all": voice_inputs_all},
    }
    return res


async def get_voice_inputs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VoiceInputs)
    query = query.filter(and_(models.VoiceInputs.id == id))

    voice_inputs_one = query.first()

    voice_inputs_one = (
        (
            voice_inputs_one.to_dict()
            if hasattr(voice_inputs_one, "to_dict")
            else vars(voice_inputs_one)
        )
        if voice_inputs_one
        else voice_inputs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voice_inputs_one": voice_inputs_one},
    }
    return res


async def post_voice_inputs(
    request: Request,
    db: Session,
    raw_data: schemas.PostVoiceInputs,
):
    session_id: Union[int, float] = raw_data.session_id
    farmer_id: Union[int, float] = raw_data.farmer_id
    audio_url: str = raw_data.audio_url
    transcribed_text: str = raw_data.transcribed_text
    detected_language: str = raw_data.detected_language
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    record_to_be_added = {
        "audio_url": audio_url,
        "farmer_id": farmer_id,
        "session_id": session_id,
        "recorded_at_dt": recorded_at_dt,
        "transcribed_text": transcribed_text,
        "detected_language": detected_language,
    }
    new_voice_inputs = models.VoiceInputs(**record_to_be_added)
    db.add(new_voice_inputs)
    db.commit()
    db.refresh(new_voice_inputs)
    voice_inputs_inserted_record = new_voice_inputs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voice_inputs_inserted_record": voice_inputs_inserted_record},
    }
    return res


async def put_voice_inputs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVoiceInputsId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    farmer_id: Union[int, float] = raw_data.farmer_id
    audio_url: str = raw_data.audio_url
    transcribed_text: str = raw_data.transcribed_text
    detected_language: str = raw_data.detected_language
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    query = db.query(models.VoiceInputs)
    query = query.filter(and_(models.VoiceInputs.id == id))
    voice_inputs_edited_record = query.first()

    if voice_inputs_edited_record:
        for key, value in {
            "id": id,
            "audio_url": audio_url,
            "farmer_id": farmer_id,
            "session_id": session_id,
            "recorded_at_dt": recorded_at_dt,
            "transcribed_text": transcribed_text,
            "detected_language": detected_language,
        }.items():
            setattr(voice_inputs_edited_record, key, value)

        db.commit()

        db.refresh(voice_inputs_edited_record)

        voice_inputs_edited_record = (
            voice_inputs_edited_record.to_dict()
            if hasattr(voice_inputs_edited_record, "to_dict")
            else vars(voice_inputs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voice_inputs_edited_record": voice_inputs_edited_record},
    }
    return res


async def delete_voice_inputs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VoiceInputs)
    query = query.filter(and_(models.VoiceInputs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        voice_inputs_deleted = record_to_delete.to_dict()
    else:
        voice_inputs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voice_inputs_deleted": voice_inputs_deleted},
    }
    return res


async def get_chat_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.ChatSessions)

    chat_sessions_all = query.all()
    chat_sessions_all = (
        [new_data.to_dict() for new_data in chat_sessions_all]
        if chat_sessions_all
        else chat_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_sessions_all": chat_sessions_all},
    }
    return res


async def get_chat_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatSessions)
    query = query.filter(and_(models.ChatSessions.id == id))

    chat_sessions_one = query.first()

    chat_sessions_one = (
        (
            chat_sessions_one.to_dict()
            if hasattr(chat_sessions_one, "to_dict")
            else vars(chat_sessions_one)
        )
        if chat_sessions_one
        else chat_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_sessions_one": chat_sessions_one},
    }
    return res


async def post_chat_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostChatSessions,
):
    farmer_id: Union[int, float] = raw_data.farmer_id
    agent_type: str = raw_data.agent_type
    messages: str = raw_data.messages
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)

    record_to_be_added = {
        "messages": messages,
        "farmer_id": farmer_id,
        "agent_type": agent_type,
        "ended_at_dt": ended_at_dt,
        "started_at_dt": started_at_dt,
    }
    new_chat_sessions = models.ChatSessions(**record_to_be_added)
    db.add(new_chat_sessions)
    db.commit()
    db.refresh(new_chat_sessions)
    chat_sessions_inserted_record = new_chat_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_sessions_inserted_record": chat_sessions_inserted_record},
    }
    return res


async def put_chat_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChatSessionsId,
):
    id: str = raw_data.id
    farmer_id: Union[int, float] = raw_data.farmer_id
    agent_type: str = raw_data.agent_type
    messages: str = raw_data.messages
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)

    query = db.query(models.ChatSessions)
    query = query.filter(and_(models.ChatSessions.id == id))
    chat_sessions_edited_record = query.first()

    if chat_sessions_edited_record:
        for key, value in {
            "id": id,
            "messages": messages,
            "farmer_id": farmer_id,
            "agent_type": agent_type,
            "ended_at_dt": ended_at_dt,
            "started_at_dt": started_at_dt,
        }.items():
            setattr(chat_sessions_edited_record, key, value)

        db.commit()

        db.refresh(chat_sessions_edited_record)

        chat_sessions_edited_record = (
            chat_sessions_edited_record.to_dict()
            if hasattr(chat_sessions_edited_record, "to_dict")
            else vars(chat_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_sessions_edited_record": chat_sessions_edited_record},
    }
    return res


async def delete_chat_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatSessions)
    query = query.filter(and_(models.ChatSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chat_sessions_deleted = record_to_delete.to_dict()
    else:
        chat_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_sessions_deleted": chat_sessions_deleted},
    }
    return res


async def put_pest_detections_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPestDetectionsId,
):
    id: str = raw_data.id
    plot_id: Union[int, float] = raw_data.plot_id
    pest_name: str = raw_data.pest_name
    severity_level: Union[int, float] = raw_data.severity_level
    detection_confidence: float = raw_data.detection_confidence
    recommended_treatment: str = raw_data.recommended_treatment
    animation_key: str = raw_data.animation_key
    detected_at_dt: str = convert_to_datetime(raw_data.detected_at_dt)

    query = db.query(models.PestDetections)
    query = query.filter(and_(models.PestDetections.id == id))
    pest_detections_edited_record = query.first()

    if pest_detections_edited_record:
        for key, value in {
            "id": id,
            "plot_id": plot_id,
            "pest_name": pest_name,
            "animation_key": animation_key,
            "detected_at_dt": detected_at_dt,
            "severity_level": severity_level,
            "detection_confidence": detection_confidence,
            "recommended_treatment": recommended_treatment,
        }.items():
            setattr(pest_detections_edited_record, key, value)

        db.commit()

        db.refresh(pest_detections_edited_record)

        pest_detections_edited_record = (
            pest_detections_edited_record.to_dict()
            if hasattr(pest_detections_edited_record, "to_dict")
            else vars(pest_detections_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pest_detections_edited_record": pest_detections_edited_record},
    }
    return res


async def delete_pest_detections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PestDetections)
    query = query.filter(and_(models.PestDetections.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        pest_detections_deleted = record_to_delete.to_dict()
    else:
        pest_detections_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pest_detections_deleted": pest_detections_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """4V2LxJKADpkhShuM1PYMLZWQqSqfVERgfU2bhuKnKzo="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_irrigation_schedules_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IrrigationSchedules)
    query = query.filter(and_(models.IrrigationSchedules.id == id))

    irrigation_schedules_one = query.first()

    irrigation_schedules_one = (
        (
            irrigation_schedules_one.to_dict()
            if hasattr(irrigation_schedules_one, "to_dict")
            else vars(irrigation_schedules_one)
        )
        if irrigation_schedules_one
        else irrigation_schedules_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"irrigation_schedules_one": irrigation_schedules_one},
    }
    return res


async def post_irrigation_schedules(
    request: Request,
    db: Session,
    raw_data: schemas.PostIrrigationSchedules,
):
    plot_id: Union[int, float] = raw_data.plot_id
    farmer_id: Union[int, float] = raw_data.farmer_id
    schedule_date: str = convert_to_datetime(raw_data.schedule_date)
    recommended_volume_liters: float = raw_data.recommended_volume_liters
    weather_icon_key: str = raw_data.weather_icon_key
    is_reminder_set: Union[int, float] = raw_data.is_reminder_set
    reminder_sent_dt: str = convert_to_datetime(raw_data.reminder_sent_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "plot_id": plot_id,
        "farmer_id": farmer_id,
        "created_at_dt": created_at_dt,
        "schedule_date": schedule_date,
        "is_reminder_set": is_reminder_set,
        "reminder_sent_dt": reminder_sent_dt,
        "weather_icon_key": weather_icon_key,
        "recommended_volume_liters": recommended_volume_liters,
    }
    new_irrigation_schedules = models.IrrigationSchedules(**record_to_be_added)
    db.add(new_irrigation_schedules)
    db.commit()
    db.refresh(new_irrigation_schedules)
    irrigation_schedules_inserted_record = new_irrigation_schedules.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "irrigation_schedules_inserted_record": irrigation_schedules_inserted_record
        },
    }
    return res


async def put_irrigation_schedules_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutIrrigationSchedulesId,
):
    id: str = raw_data.id
    plot_id: Union[int, float] = raw_data.plot_id
    farmer_id: Union[int, float] = raw_data.farmer_id
    schedule_date: str = convert_to_datetime(raw_data.schedule_date)
    recommended_volume_liters: float = raw_data.recommended_volume_liters
    weather_icon_key: str = raw_data.weather_icon_key
    is_reminder_set: Union[int, float] = raw_data.is_reminder_set
    reminder_sent_dt: str = convert_to_datetime(raw_data.reminder_sent_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.IrrigationSchedules)
    query = query.filter(and_(models.IrrigationSchedules.id == id))
    irrigation_schedules_edited_record = query.first()

    if irrigation_schedules_edited_record:
        for key, value in {
            "id": id,
            "plot_id": plot_id,
            "farmer_id": farmer_id,
            "created_at_dt": created_at_dt,
            "schedule_date": schedule_date,
            "is_reminder_set": is_reminder_set,
            "reminder_sent_dt": reminder_sent_dt,
            "weather_icon_key": weather_icon_key,
            "recommended_volume_liters": recommended_volume_liters,
        }.items():
            setattr(irrigation_schedules_edited_record, key, value)

        db.commit()

        db.refresh(irrigation_schedules_edited_record)

        irrigation_schedules_edited_record = (
            irrigation_schedules_edited_record.to_dict()
            if hasattr(irrigation_schedules_edited_record, "to_dict")
            else vars(irrigation_schedules_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "irrigation_schedules_edited_record": irrigation_schedules_edited_record
        },
    }
    return res


async def delete_irrigation_schedules_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IrrigationSchedules)
    query = query.filter(and_(models.IrrigationSchedules.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        irrigation_schedules_deleted = record_to_delete.to_dict()
    else:
        irrigation_schedules_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"irrigation_schedules_deleted": irrigation_schedules_deleted},
    }
    return res


async def get_broadcast_alert_recipients(
    request: Request,
    db: Session,
):

    query = db.query(models.BroadcastAlertRecipients)

    broadcast_alert_recipients_all = query.all()
    broadcast_alert_recipients_all = (
        [new_data.to_dict() for new_data in broadcast_alert_recipients_all]
        if broadcast_alert_recipients_all
        else broadcast_alert_recipients_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"broadcast_alert_recipients_all": broadcast_alert_recipients_all},
    }
    return res


async def get_broadcast_alert_recipients_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BroadcastAlertRecipients)
    query = query.filter(and_(models.BroadcastAlertRecipients.id == id))

    broadcast_alert_recipients_one = query.first()

    broadcast_alert_recipients_one = (
        (
            broadcast_alert_recipients_one.to_dict()
            if hasattr(broadcast_alert_recipients_one, "to_dict")
            else vars(broadcast_alert_recipients_one)
        )
        if broadcast_alert_recipients_one
        else broadcast_alert_recipients_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"broadcast_alert_recipients_one": broadcast_alert_recipients_one},
    }
    return res


async def post_broadcast_alert_recipients(
    request: Request,
    db: Session,
    raw_data: schemas.PostBroadcastAlertRecipients,
):
    broadcast_alert_id: Union[int, float] = raw_data.broadcast_alert_id
    farmer_id: Union[int, float] = raw_data.farmer_id
    is_read: Union[int, float] = raw_data.is_read
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "farmer_id": farmer_id,
        "read_at_dt": read_at_dt,
        "broadcast_alert_id": broadcast_alert_id,
    }
    new_broadcast_alert_recipients = models.BroadcastAlertRecipients(
        **record_to_be_added
    )
    db.add(new_broadcast_alert_recipients)
    db.commit()
    db.refresh(new_broadcast_alert_recipients)
    broadcast_alert_recipients_inserted_record = (
        new_broadcast_alert_recipients.to_dict()
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "broadcast_alert_recipients_inserted_record": broadcast_alert_recipients_inserted_record
        },
    }
    return res


async def put_broadcast_alert_recipients_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBroadcastAlertRecipientsId,
):
    id: str = raw_data.id
    broadcast_alert_id: Union[int, float] = raw_data.broadcast_alert_id
    farmer_id: Union[int, float] = raw_data.farmer_id
    is_read: Union[int, float] = raw_data.is_read
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)

    query = db.query(models.BroadcastAlertRecipients)
    query = query.filter(and_(models.BroadcastAlertRecipients.id == id))
    broadcast_alert_recipients_edited_record = query.first()

    if broadcast_alert_recipients_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "farmer_id": farmer_id,
            "read_at_dt": read_at_dt,
            "broadcast_alert_id": broadcast_alert_id,
        }.items():
            setattr(broadcast_alert_recipients_edited_record, key, value)

        db.commit()

        db.refresh(broadcast_alert_recipients_edited_record)

        broadcast_alert_recipients_edited_record = (
            broadcast_alert_recipients_edited_record.to_dict()
            if hasattr(broadcast_alert_recipients_edited_record, "to_dict")
            else vars(broadcast_alert_recipients_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "broadcast_alert_recipients_edited_record": broadcast_alert_recipients_edited_record
        },
    }
    return res


async def get_climate_readings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ClimateReadings)
    query = query.filter(and_(models.ClimateReadings.id == id))

    climate_readings_one = query.first()

    climate_readings_one = (
        (
            climate_readings_one.to_dict()
            if hasattr(climate_readings_one, "to_dict")
            else vars(climate_readings_one)
        )
        if climate_readings_one
        else climate_readings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"climate_readings_one": climate_readings_one},
    }
    return res


async def get_agent_status(
    request: Request,
    db: Session,
):

    query = db.query(models.AgentStatus)

    agent_status_all = query.all()
    agent_status_all = (
        [new_data.to_dict() for new_data in agent_status_all]
        if agent_status_all
        else agent_status_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agent_status_all": agent_status_all},
    }
    return res


async def get_agent_status_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AgentStatus)
    query = query.filter(and_(models.AgentStatus.id == id))

    agent_status_one = query.first()

    agent_status_one = (
        (
            agent_status_one.to_dict()
            if hasattr(agent_status_one, "to_dict")
            else vars(agent_status_one)
        )
        if agent_status_one
        else agent_status_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agent_status_one": agent_status_one},
    }
    return res


async def post_agent_status(
    request: Request,
    db: Session,
    raw_data: schemas.PostAgentStatus,
):
    agent_type: str = raw_data.agent_type
    is_active: Union[int, float] = raw_data.is_active
    last_response_dt: str = convert_to_datetime(raw_data.last_response_dt)
    last_alert_dt: str = convert_to_datetime(raw_data.last_alert_dt)
    status_message: str = raw_data.status_message
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "is_active": is_active,
        "agent_type": agent_type,
        "last_alert_dt": last_alert_dt,
        "updated_at_dt": updated_at_dt,
        "status_message": status_message,
        "last_response_dt": last_response_dt,
    }
    new_agent_status = models.AgentStatus(**record_to_be_added)
    db.add(new_agent_status)
    db.commit()
    db.refresh(new_agent_status)
    agent_status_inserted_record = new_agent_status.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agent_status_inserted_record": agent_status_inserted_record},
    }
    return res


async def put_agent_status_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAgentStatusId,
):
    id: str = raw_data.id
    agent_type: str = raw_data.agent_type
    is_active: Union[int, float] = raw_data.is_active
    last_response_dt: str = convert_to_datetime(raw_data.last_response_dt)
    last_alert_dt: str = convert_to_datetime(raw_data.last_alert_dt)
    status_message: str = raw_data.status_message
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.AgentStatus)
    query = query.filter(and_(models.AgentStatus.id == id))
    agent_status_edited_record = query.first()

    if agent_status_edited_record:
        for key, value in {
            "id": id,
            "is_active": is_active,
            "agent_type": agent_type,
            "last_alert_dt": last_alert_dt,
            "updated_at_dt": updated_at_dt,
            "status_message": status_message,
            "last_response_dt": last_response_dt,
        }.items():
            setattr(agent_status_edited_record, key, value)

        db.commit()

        db.refresh(agent_status_edited_record)

        agent_status_edited_record = (
            agent_status_edited_record.to_dict()
            if hasattr(agent_status_edited_record, "to_dict")
            else vars(agent_status_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agent_status_edited_record": agent_status_edited_record},
    }
    return res


async def delete_agent_status_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AgentStatus)
    query = query.filter(and_(models.AgentStatus.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        agent_status_deleted = record_to_delete.to_dict()
    else:
        agent_status_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agent_status_deleted": agent_status_deleted},
    }
    return res


async def delete_farmers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Farmers)
    query = query.filter(and_(models.Farmers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        farmers_deleted = record_to_delete.to_dict()
    else:
        farmers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farmers_deleted": farmers_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzYWRkYW0uaHVzc2FpbkBydXJ0ZWNoZm9yYXJheWFucy5jb20iLCAidXNlcl9pZCI6ICI0YjI5NjQzNjM0NjM0NjZjYjY5MTQ4MDNjY2E0ODU0OSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJTYWRkYW1IdXNzYWluIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgxNTE3MTkwLCAiZXhwaXJ5X3RpbWUiOiAxNzgxNTE3MTkwfRgTWKD2tAarUfhvTTvklnrt7mjEm5r32jU7c-_AsyO-93eUezjYAOePcifdh8rk813cC6hFfGP-1SQL_0s7cgc",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_a362005111cd44f796e14164a7a4bb83",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_broadcast_alert_recipients_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BroadcastAlertRecipients)
    query = query.filter(and_(models.BroadcastAlertRecipients.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        broadcast_alert_recipients_deleted = record_to_delete.to_dict()
    else:
        broadcast_alert_recipients_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "broadcast_alert_recipients_deleted": broadcast_alert_recipients_deleted
        },
    }
    return res


async def get_ndvi_readings(
    request: Request,
    db: Session,
):

    query = db.query(models.NdviReadings)

    ndvi_readings_all = query.all()
    ndvi_readings_all = (
        [new_data.to_dict() for new_data in ndvi_readings_all]
        if ndvi_readings_all
        else ndvi_readings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ndvi_readings_all": ndvi_readings_all},
    }
    return res


async def get_field_officers(
    request: Request,
    db: Session,
):

    query = db.query(models.FieldOfficers)

    field_officers_all = query.all()
    field_officers_all = (
        [new_data.to_dict() for new_data in field_officers_all]
        if field_officers_all
        else field_officers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"field_officers_all": field_officers_all},
    }
    return res


async def get_field_officers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FieldOfficers)
    query = query.filter(and_(models.FieldOfficers.id == id))

    field_officers_one = query.first()

    field_officers_one = (
        (
            field_officers_one.to_dict()
            if hasattr(field_officers_one, "to_dict")
            else vars(field_officers_one)
        )
        if field_officers_one
        else field_officers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"field_officers_one": field_officers_one},
    }
    return res


async def get_ndvi_readings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NdviReadings)
    query = query.filter(and_(models.NdviReadings.id == id))

    ndvi_readings_one = query.first()

    ndvi_readings_one = (
        (
            ndvi_readings_one.to_dict()
            if hasattr(ndvi_readings_one, "to_dict")
            else vars(ndvi_readings_one)
        )
        if ndvi_readings_one
        else ndvi_readings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ndvi_readings_one": ndvi_readings_one},
    }
    return res


async def post_ndvi_readings(
    request: Request,
    db: Session,
    raw_data: schemas.PostNdviReadings,
):
    plot_id: Union[int, float] = raw_data.plot_id
    ndvi_value: float = raw_data.ndvi_value
    health_band: str = raw_data.health_band
    color_overlay_key: str = raw_data.color_overlay_key
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    record_to_be_added = {
        "plot_id": plot_id,
        "ndvi_value": ndvi_value,
        "health_band": health_band,
        "recorded_at_dt": recorded_at_dt,
        "color_overlay_key": color_overlay_key,
    }
    new_ndvi_readings = models.NdviReadings(**record_to_be_added)
    db.add(new_ndvi_readings)
    db.commit()
    db.refresh(new_ndvi_readings)
    ndvi_readings_inserted_record = new_ndvi_readings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ndvi_readings_inserted_record": ndvi_readings_inserted_record},
    }
    return res


async def put_ndvi_readings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNdviReadingsId,
):
    id: str = raw_data.id
    plot_id: Union[int, float] = raw_data.plot_id
    ndvi_value: float = raw_data.ndvi_value
    health_band: str = raw_data.health_band
    color_overlay_key: str = raw_data.color_overlay_key
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    query = db.query(models.NdviReadings)
    query = query.filter(and_(models.NdviReadings.id == id))
    ndvi_readings_edited_record = query.first()

    if ndvi_readings_edited_record:
        for key, value in {
            "id": id,
            "plot_id": plot_id,
            "ndvi_value": ndvi_value,
            "health_band": health_band,
            "recorded_at_dt": recorded_at_dt,
            "color_overlay_key": color_overlay_key,
        }.items():
            setattr(ndvi_readings_edited_record, key, value)

        db.commit()

        db.refresh(ndvi_readings_edited_record)

        ndvi_readings_edited_record = (
            ndvi_readings_edited_record.to_dict()
            if hasattr(ndvi_readings_edited_record, "to_dict")
            else vars(ndvi_readings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ndvi_readings_edited_record": ndvi_readings_edited_record},
    }
    return res


async def delete_ndvi_readings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NdviReadings)
    query = query.filter(and_(models.NdviReadings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ndvi_readings_deleted = record_to_delete.to_dict()
    else:
        ndvi_readings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ndvi_readings_deleted": ndvi_readings_deleted},
    }
    return res


async def put_farm_plots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFarmPlotsId,
):
    id: str = raw_data.id
    farmer_id: Union[int, float] = raw_data.farmer_id
    plot_name: str = raw_data.plot_name
    area_acres: float = raw_data.area_acres
    crop_type: str = raw_data.crop_type
    sowing_date_dt: str = convert_to_datetime(raw_data.sowing_date_dt)
    location_polygon: str = raw_data.location_polygon
    soil_type: str = raw_data.soil_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.FarmPlots)
    query = query.filter(and_(models.FarmPlots.id == id))
    farm_plots_edited_record = query.first()

    if farm_plots_edited_record:
        for key, value in {
            "id": id,
            "crop_type": crop_type,
            "farmer_id": farmer_id,
            "plot_name": plot_name,
            "soil_type": soil_type,
            "area_acres": area_acres,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "sowing_date_dt": sowing_date_dt,
            "location_polygon": location_polygon,
        }.items():
            setattr(farm_plots_edited_record, key, value)

        db.commit()

        db.refresh(farm_plots_edited_record)

        farm_plots_edited_record = (
            farm_plots_edited_record.to_dict()
            if hasattr(farm_plots_edited_record, "to_dict")
            else vars(farm_plots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farm_plots_edited_record": farm_plots_edited_record},
    }
    return res


async def delete_farm_plots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FarmPlots)
    query = query.filter(and_(models.FarmPlots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        farm_plots_deleted = record_to_delete.to_dict()
    else:
        farm_plots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farm_plots_deleted": farm_plots_deleted},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_field_officers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFieldOfficersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone_number: str = raw_data.phone_number
    assigned_region: str = raw_data.assigned_region
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.FieldOfficers)
    query = query.filter(and_(models.FieldOfficers.id == id))
    field_officers_edited_record = query.first()

    if field_officers_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "phone_number": phone_number,
            "created_at_dt": created_at_dt,
            "assigned_region": assigned_region,
        }.items():
            setattr(field_officers_edited_record, key, value)

        db.commit()

        db.refresh(field_officers_edited_record)

        field_officers_edited_record = (
            field_officers_edited_record.to_dict()
            if hasattr(field_officers_edited_record, "to_dict")
            else vars(field_officers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"field_officers_edited_record": field_officers_edited_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def put_agent_alerts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAgentAlertsId,
):
    id: str = raw_data.id
    plot_id: Union[int, float] = raw_data.plot_id
    agent_type: str = raw_data.agent_type
    severity_level: Union[int, float] = raw_data.severity_level
    alert_message: str = raw_data.alert_message
    animation_key: str = raw_data.animation_key
    recommended_action: str = raw_data.recommended_action
    is_read: Union[int, float] = raw_data.is_read
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)

    query = db.query(models.AgentAlerts)
    query = query.filter(and_(models.AgentAlerts.id == id))
    agent_alerts_edited_record = query.first()

    if agent_alerts_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "plot_id": plot_id,
            "agent_type": agent_type,
            "alert_message": alert_message,
            "animation_key": animation_key,
            "severity_level": severity_level,
            "triggered_at_dt": triggered_at_dt,
            "recommended_action": recommended_action,
        }.items():
            setattr(agent_alerts_edited_record, key, value)

        db.commit()

        db.refresh(agent_alerts_edited_record)

        agent_alerts_edited_record = (
            agent_alerts_edited_record.to_dict()
            if hasattr(agent_alerts_edited_record, "to_dict")
            else vars(agent_alerts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agent_alerts_edited_record": agent_alerts_edited_record},
    }
    return res


async def delete_agent_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AgentAlerts)
    query = query.filter(and_(models.AgentAlerts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        agent_alerts_deleted = record_to_delete.to_dict()
    else:
        agent_alerts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agent_alerts_deleted": agent_alerts_deleted},
    }
    return res


async def delete_field_officers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FieldOfficers)
    query = query.filter(and_(models.FieldOfficers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        field_officers_deleted = record_to_delete.to_dict()
    else:
        field_officers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"field_officers_deleted": field_officers_deleted},
    }
    return res


async def post_climate_readings(
    request: Request,
    db: Session,
    raw_data: schemas.PostClimateReadings,
):
    plot_id: Union[int, float] = raw_data.plot_id
    temperature_celsius: float = raw_data.temperature_celsius
    humidity_percent: float = raw_data.humidity_percent
    rainfall_mm: float = raw_data.rainfall_mm
    forecast_icon_key: str = raw_data.forecast_icon_key
    heat_stress_flag: Union[int, float] = raw_data.heat_stress_flag
    frost_risk_flag: Union[int, float] = raw_data.frost_risk_flag
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    record_to_be_added = {
        "plot_id": plot_id,
        "rainfall_mm": rainfall_mm,
        "recorded_at_dt": recorded_at_dt,
        "frost_risk_flag": frost_risk_flag,
        "heat_stress_flag": heat_stress_flag,
        "humidity_percent": humidity_percent,
        "forecast_icon_key": forecast_icon_key,
        "temperature_celsius": temperature_celsius,
    }
    new_climate_readings = models.ClimateReadings(**record_to_be_added)
    db.add(new_climate_readings)
    db.commit()
    db.refresh(new_climate_readings)
    climate_readings_inserted_record = new_climate_readings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"climate_readings_inserted_record": climate_readings_inserted_record},
    }
    return res


async def put_climate_readings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutClimateReadingsId,
):
    id: str = raw_data.id
    plot_id: Union[int, float] = raw_data.plot_id
    temperature_celsius: float = raw_data.temperature_celsius
    humidity_percent: float = raw_data.humidity_percent
    rainfall_mm: float = raw_data.rainfall_mm
    forecast_icon_key: str = raw_data.forecast_icon_key
    heat_stress_flag: Union[int, float] = raw_data.heat_stress_flag
    frost_risk_flag: Union[int, float] = raw_data.frost_risk_flag
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    query = db.query(models.ClimateReadings)
    query = query.filter(and_(models.ClimateReadings.id == id))
    climate_readings_edited_record = query.first()

    if climate_readings_edited_record:
        for key, value in {
            "id": id,
            "plot_id": plot_id,
            "rainfall_mm": rainfall_mm,
            "recorded_at_dt": recorded_at_dt,
            "frost_risk_flag": frost_risk_flag,
            "heat_stress_flag": heat_stress_flag,
            "humidity_percent": humidity_percent,
            "forecast_icon_key": forecast_icon_key,
            "temperature_celsius": temperature_celsius,
        }.items():
            setattr(climate_readings_edited_record, key, value)

        db.commit()

        db.refresh(climate_readings_edited_record)

        climate_readings_edited_record = (
            climate_readings_edited_record.to_dict()
            if hasattr(climate_readings_edited_record, "to_dict")
            else vars(climate_readings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"climate_readings_edited_record": climate_readings_edited_record},
    }
    return res


async def delete_climate_readings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ClimateReadings)
    query = query.filter(and_(models.ClimateReadings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        climate_readings_deleted = record_to_delete.to_dict()
    else:
        climate_readings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"climate_readings_deleted": climate_readings_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def put_broadcast_alerts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBroadcastAlertsId,
):
    id: str = raw_data.id
    officer_id: Union[int, float] = raw_data.officer_id
    title: str = raw_data.title
    message: str = raw_data.message
    animation_key: str = raw_data.animation_key
    target_region: str = raw_data.target_region
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    query = db.query(models.BroadcastAlerts)
    query = query.filter(and_(models.BroadcastAlerts.id == id))
    broadcast_alerts_edited_record = query.first()

    if broadcast_alerts_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "message": message,
            "officer_id": officer_id,
            "sent_at_dt": sent_at_dt,
            "animation_key": animation_key,
            "target_region": target_region,
        }.items():
            setattr(broadcast_alerts_edited_record, key, value)

        db.commit()

        db.refresh(broadcast_alerts_edited_record)

        broadcast_alerts_edited_record = (
            broadcast_alerts_edited_record.to_dict()
            if hasattr(broadcast_alerts_edited_record, "to_dict")
            else vars(broadcast_alerts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"broadcast_alerts_edited_record": broadcast_alerts_edited_record},
    }
    return res


async def delete_broadcast_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BroadcastAlerts)
    query = query.filter(and_(models.BroadcastAlerts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        broadcast_alerts_deleted = record_to_delete.to_dict()
    else:
        broadcast_alerts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"broadcast_alerts_deleted": broadcast_alerts_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """4V2LxJKADpkhShuM1PYMLZWQqSqfVERgfU2bhuKnKzo=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
