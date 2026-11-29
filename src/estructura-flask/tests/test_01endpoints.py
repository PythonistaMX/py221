import pytest
from apiflaskdemo import create_app
from apiflaskdemo.project.models import db, Alumno
from apiflaskdemo.project.schemas import AlumnoSchema
from flask import Request

app = create_app()

@pytest.fixture
def client():
    with app.test_client() as client:
        yield client


def test_get_alumnos(client):
    r = client.get('/api/')
    assert r.status == '200 OK'
    data = r.get_json()
    assert type(data) is list
    for alumno in data:
        AlumnoSchema().load(data=alumno)