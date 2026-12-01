pipeline {
    agent any

    environment {
        AWS_REGION   = 'us-east-1'
        ECR_REPO     = 'my-repo'
        IMAGE_TAG    = 'latest'
        SERVICE_NAME = 'llmops-medical-service'
    }

    stages {
        stage('Clone Github Repo') {
            steps {
                script {
                    echo 'Cloning Github repo to Jenkins...'
                    checkout scmGit(branches: [[name: '*/main']], extensions: [], userRemoteConfigs: [[credentialsId: 'github_token', url: 'https://github.com/vasavikandala/RAG-MEDICAL-CHATBOT.git']])
                }
            }
        }

        stage('Build, Scan, and Push Docker Image to ECR') {
            steps {
                withCredentials([[$class: 'AmazonWebServicesCredentialsBinding', credentialsId: 'aws-token']]) {
                    script {
                        def accountId = sh(script: "aws sts get-caller-identity --query Account --output text", returnStdout: true).trim()
                        def ecrUrl = "${accountId}.dkr.ecr.${env.AWS_REGION}.amazonaws.com/${env.ECR_REPO}"
                        def imageFullTag = "${ecrUrl}:${IMAGE_TAG}"

                        sh """
                        aws ecr get-login-password --region ${AWS_REGION} | docker login --username AWS --password-stdin ${ecrUrl}
                        docker build -t ${env.ECR_REPO}:${IMAGE_TAG} .
                        trivy image --severity HIGH,CRITICAL --format json -o trivy-report.json ${env.ECR_REPO}:${IMAGE_TAG}
                        docker tag ${env.ECR_REPO}:${IMAGE_TAG} ${imageFullTag}
                        docker push ${imageFullTag}
                        """
                        archiveArtifacts artifacts: 'trivy-report.json', allowEmptyArchive: true
                    }
                }
            }
        }   

        // stage('Deploy to AWS App Runner') {
        //     steps {
        //         script {
        //             withCredentials([[$class: 'AmazonWebServicesCredentialsBinding', credentialsId: 'aws-credentials']]) {
        //                 def accountId    = sh(script: "aws sts get-caller-identity --query Account --output text", returnStdout: true).trim()
        //                 def ecrUrl       = "${accountId}.dkr.ecr.${env.AWS_REGION}.amazonaws.com"
        //                 def imageFullTag = "${ecrUrl}/${env.ECR_REPO}:${env.IMAGE_TAG}"

        //                 echo "Triggering deployment to AWS App Runner..."

        //                 sh """
        //                     SERVICE_ARN=\$(aws apprunner list-services --region ${env.AWS_REGION} --query "ServiceSummaryList[?ServiceName=='${env.SERVICE_NAME}'].ServiceArn" --output text)
        //                     if [ -n "\$SERVICE_ARN" ]; then
        //                         aws apprunner update-service --region ${env.AWS_REGION} --service-arn "\$SERVICE_ARN" \
        //                             --source-configuration "ImageRepository={ImageIdentifier=${imageFullTag},ImageRepositoryType=ECR,ImageConfiguration={Port=5000}}"
        //                     else
        //                         echo "App Runner service ${env.SERVICE_NAME} not found. Create it first in AWS Console."
        //                     fi
        //                 """
        //             }
        //         }
        //     }
        // }
    }
}