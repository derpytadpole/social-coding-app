pipeline {
  agent any
  options { disableConcurrentBuilds() }
  stages {
    stage('Install') {
      steps {
        sh 'python3 -m venv venv'
        sh 'venv/bin/pip install -r requirements.txt'
      }
    }
    stage('Test') {
      steps { sh 'venv/bin/python -m unittest discover -v' }
    }
    stage('Deploy') {
      when { branch 'main' }
      steps { sh 'bash deploy.sh' }
    }
    stage('Announce') {
      when { branch 'main' }
      environment {
        WEBEX_TOKEN = credentials('webex-token')
        WEBEX_ROOM_ID = credentials('webex-room-id')
      }
      steps {
        sh '''
          export MEMBER="$(git log -1 --pretty=%an)"
          export FEATURE="$(git log -1 --pretty=%s)"
          venv/bin/python notify.py
        '''
      }
    }
  }
}
