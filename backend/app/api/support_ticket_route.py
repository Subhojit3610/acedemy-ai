from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.models import SupportTicket, SupportTicketResponse, User
from app.core.schemas import SupportTicketCreate
from app.core.utils import hash_password, verify_password

router = APIRouter()

@router.post("/create-support-ticket", response_model=dict)
def create_support_ticket(support_ticket: SupportTicketCreate, db: Session = Depends(get_db)):
    
    new_support_ticket = SupportTicket(
        subject = support_ticket.subject,  
        description = support_ticket.description,
        priority = support_ticket.priority, 
        status = support_ticket.status,
        category = support_ticket.category
        )
    
    db.add(new_support_ticket)
    db.commit()
    db.refresh(new_support_ticket)
    
    maxlen = min(10, len(new_support_ticket.subject))
    return {"message": f"Support Ticket created successfully subject - {new_support_ticket.subject[:maxlen]}"}


@router.get("/support-tickets", response_model=List[SupportTicketResponse])
def get_support_tickets(db: Session = Depends(get_db)):
    try:
        # Fetch all support tickets from the database
        support_tickets = db.query(SupportTicket).all()

        # Return the list of support tickets
        return support_tickets

    except Exception as e:
        return {"message": f"Error fetching support tickets: {str(e)}", "data": []}

@router.delete("/support-tickets/{ticket_id}", response_model=dict)
def delete_support_ticket(ticket_id: int, db: Session = Depends(get_db)):
    """
    Deletes a support ticket by its ID.
    """
    support_ticket = db.query(SupportTicket).filter(SupportTicket.id == ticket_id).first()
    
    if not support_ticket:
        raise HTTPException(status_code=404, detail="Support Ticket not found.")

    db.delete(support_ticket)
    db.commit()

    return {"message": f"Support Ticket with ID {ticket_id} deleted successfully."}
