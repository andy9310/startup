from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from .base import CommonColumnModel

class CompanyField(CommonColumnModel):
    """
    Represents a hierarchical industry classification (e.g., ISIC).
    A company can be associated with multiple fields.
    """
    __tablename__ = 'company_fields'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True, comment="The name of the industry, e.g., 'Manufacture of food products'")
    code = Column(String(50), unique=True, index=True, nullable=True, comment="The official classification code, e.g., ISIC '10'")
    description = Column(Text, nullable=True, comment="A detailed description of the field")
    
    # Self-referencing foreign key for the hierarchy
    parent_id = Column(Integer, ForeignKey('company_fields.id'), nullable=True, comment="The ID of the parent field")
    
    # Self-referencing relationship
    parent = relationship("CompanyField", remote_side=[id], back_populates="children")
    children = relationship("CompanyField", back_populates="parent")

    # Many-to-many relationship back to Company
    companies = relationship("Company", secondary="company_field_association", back_populates="fields")

    def __repr__(self):
        return f"<CompanyField(id={self.id}, name='{self.name}')>"
