from sqlalchemy import Column, Integer, String, Text, Table, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base, CommonColumnModel

# --- Association Table for Many-to-Many Relationship ---
# This table links the Company and CompanyField models.
# It only contains foreign keys to the two tables it connects.
company_field_association = Table('company_field_association', Base.metadata,
    Column('company_id', Integer, ForeignKey('companies.id'), primary_key=True),
    Column('company_field_id', Integer, ForeignKey('company_fields.id'), primary_key=True)
)

class Company(CommonColumnModel):
    """
    Represents a partner, distributor, or target company.
    This is the central table of the application.
    """
    __tablename__ = 'company'

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(255), nullable=False, index=True, comment="The legal name of the company")
    headquarter_country = Column(String(100), index=True, comment="The country where the company is located")
    website_url = Column(String(255), nullable=True)
    contact_info = Column(Text, nullable=True, comment="Stored contact details like email, phone, address")
    notes = Column(Text, nullable=True, comment="General notes and logs from the sales manager")

    # --- SQLAlchemy Relationships ---

    # One-to-Many relationship: A company can have many products.
    # The 'cascade' option ensures that when a company is deleted, its products are also deleted.
    products = relationship("CompanyProduct", back_populates="company", cascade="all, delete-orphan")

    # Many-to-Many relationship: A company can operate in many fields (industries).
    # This uses the 'secondary' association table defined above.
    fields = relationship("CompanyField", secondary=company_field_association, back_populates="companies")

    def __repr__(self):
        return f"<Company(id={self.id}, name='{self.name}')>"

