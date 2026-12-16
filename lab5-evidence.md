## Deployment, Pods, and Service
NAME                         READY   STATUS    RESTARTS   AGE
pod/ml-app-c4587676b-s24f9   1/1     Running   0          24h

NAME             TYPE        CLUSTER-IP   EXTERNAL-IP   PORT(S)    AGE
service/ml-app   ClusterIP   10.101.5.1   <none>        8000/TCP   25h
## HPA
NAME         REFERENCE           TARGETS       MINPODS   MAXPODS   REPLICAS   AGE
ml-app-hpa   Deployment/ml-app   cpu: 1%/70%   1         5         1          25h
## Gateway API Resources
NAME                                           CONTROLLER                                      ACCEPTED   AGE
gatewayclass.gateway.networking.k8s.io/envoy   gateway.envoyproxy.io/gatewayclass-controller   True       15m

NAME                                           CLASS   ADDRESS     PROGRAMMED   AGE
gateway.gateway.networking.k8s.io/ml-gateway   envoy   127.0.0.1   True         25h

NAME                                               HOSTNAMES   AGE
httproute.gateway.networking.k8s.io/ml-app-route               25h
