from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from .base import CommonColumnModel

class CompanyProduct(CommonColumnModel):
    """
    Represents a specific product offered by a company.
    Each product belongs to a single company.
    """
    __tablename__ = 'general_product'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True, comment="Product's name, e.g., 'Organic Coconut Water'")
    product_type = Column(String(100), index=True, comment="General product category, e.g., 'Beverage'")
    description = Column(Text, nullable=True, comment="Detailed information about the product")
    hs_code = Column(String(50), index=True, nullable=True, comment="The international Harmonized System (HS) code")

    # Foreign key to the companies table
    company_id = Column(Integer, ForeignKey('companies.id'), nullable=False, index=True)

    # Relationship to the parent Company object
    company = relationship("Company", back_populates="products")

    def __repr__(self):
        return f"<CompanyProduct(id={self.id}, name='{self.name}')>"
