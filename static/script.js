const API_URL = "/api/tickets";

document.getElementById('ticketForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const ticket = {
        subject: document.getElementById('subject').value,
        description: document.getElementById('description').value,
        category: document.getElementById('category').value,
        priority: document.getElementById('priority').value
    };
    
    const res = await fetch(API_URL, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(ticket)
    });
    
    if(res.ok){
        document.getElementById('ticketForm').reset();
        loadTickets(); // ticket add hone ke baad list reload karo
    }
});

async function loadTickets() {
    const res = await fetch(API_URL);
    const tickets = await res.json();
    const list = document.getElementById('ticketsList');
    list.innerHTML = '';
    
    if(tickets.length === 0){
        list.innerHTML = '<p>No tickets yet.</p>';
        return;
    }
    
    tickets.forEach(t => {
        list.innerHTML += `
        <div class="ticket">
            <h3>${t.subject} - <span style="color:blue">${t.status}</span></h3>
            <p>${t.description}</p>
            <p><b>Category:</b> ${t.category} | <b>Priority:</b> ${t.priority}</p>
            <p><small>Created: ${t.created_at}</small></p>
        </div>`;
    });
}

// page load hote hi tickets load karo
loadTickets();