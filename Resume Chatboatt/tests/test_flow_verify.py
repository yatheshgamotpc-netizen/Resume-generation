import pytest
from app import app, db, User, Resume
import json
import os

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['WTF_CSRF_ENABLED'] = False 
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.session.remove()
            db.drop_all()

def test_strict_flow_verify(client):
    # Register
    client.post('/register', data={'name': 'User', 'email': 'u@e.com', 'password': 'p'}, follow_redirects=True)
    
    # Start
    client.get('/chat')
    
    # 1. Name
    client.post('/api/chat', json={'message': 'U Name'})
    # 2. Role
    client.post('/api/chat', json={'message': 'Dev'})
    # 3. Location
    client.post('/api/chat', json={'message': 'Loc'})
    # 4. Email
    client.post('/api/chat', json={'message': 'u@e.com'})
    # 5. Contact
    client.post('/api/chat', json={'message': '123'})
    # 6. LinkedIn -> NA
    client.post('/api/chat', json={'message': 'NA'})
    
    # 7. Summary Check -> NA
    client.post('/api/chat', json={'message': 'NA'})
    
    # 8. Exp Check -> NA
    client.post('/api/chat', json={'message': 'NA'})
    
    # 9. Edu Check -> Yes
    client.post('/api/chat', json={'message': 'Yes'})
    # 10. Degree
    client.post('/api/chat', json={'message': 'Deg'})
    # 11. Field
    client.post('/api/chat', json={'message': 'Fld'})
    # 12. Uni
    client.post('/api/chat', json={'message': 'Uni'})
    # 13. Loc
    client.post('/api/chat', json={'message': 'Loc'})
    # 14. Year
    client.post('/api/chat', json={'message': '2024'})
    
    # 15. Skills
    client.post('/api/chat', json={'message': 'Py'})
    
    # 16. Cert Check -> NA
    resp = client.post('/api/chat', json={'message': 'NA'})
    
    assert resp.json['status'] == 'finished'
    
    with app.app_context():
        resume = Resume.query.first()
        content = json.loads(resume.content_json)
        print("RESUME CONTENT:", content)
        
        # Verify
        assert content['name'] == 'U Name'
        assert content.get('summary_check') == 'NA'
        assert content.get('summary_content') is None
        assert content.get('degree') == 'Deg'
        # Check generated PDF
        assert os.path.exists(content['file_path'])
