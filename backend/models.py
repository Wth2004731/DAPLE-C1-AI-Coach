from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Float
from sqlalchemy.sql import func
from database import Base

class MaterialFile(Base):
    __tablename__ = "material_files"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    file_type = Column(String, nullable=False)  # textbook / sample_exam / article / listening / image / video
    path = Column(String, nullable=False)
    extracted_text = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class MaterialAnalysis(Base):
    __tablename__ = "material_analysis"

    id = Column(Integer, primary_key=True, index=True)
    file_id = Column(Integer, nullable=True)
    analysis_type = Column(String, nullable=False)
    result_json = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ExamFocus(Base):
    __tablename__ = "exam_focus"

    id = Column(Integer, primary_key=True, index=True)
    skill = Column(String, nullable=False)  # reading / writing / listening / speaking
    focus_point = Column(String, nullable=False)
    priority = Column(String, default="medium")
    evidence = Column(Text)
    training_method = Column(Text)
    recommended_days = Column(Text)


class DailyPlan(Base):
    __tablename__ = "daily_plan"

    id = Column(Integer, primary_key=True, index=True)
    day = Column(Integer, unique=True, index=True)
    title = Column(String)
    pages = Column(String)
    exam_part = Column(String)
    goal = Column(Text)
    tasks_json = Column(Text)
    ai_tasks_json = Column(Text)
    output_requirement = Column(Text)
    estimated_time_minutes = Column(Integer, default=120)
    checklist_json = Column(Text)


class Submission(Base):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, index=True)
    day = Column(Integer, nullable=True)
    skill = Column(String, nullable=False)
    prompt = Column(Text)
    user_answer = Column(Text)
    ai_feedback = Column(Text)
    score = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ErrorNote(Base):
    __tablename__ = "error_notes"

    id = Column(Integer, primary_key=True, index=True)
    skill = Column(String, nullable=False)
    error_type = Column(String)
    original_text = Column(Text)
    corrected_text = Column(Text)
    explanation = Column(Text)
    source_submission_id = Column(Integer, nullable=True)
    mastered = Column(Boolean, default=False)
    review_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Progress(Base):
    __tablename__ = "progress"

    id = Column(Integer, primary_key=True, index=True)
    day = Column(Integer, nullable=False)
    task_name = Column(String, nullable=False)
    completed = Column(Boolean, default=False)
    time_spent_minutes = Column(Integer, default=0)
    reflection = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
