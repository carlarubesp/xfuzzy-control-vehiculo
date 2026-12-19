// Modelo del apartado 5: coche marcha atras con pedal y laser trasero.
//
// Parte de Modelback (mismo volante) y anade dos cosas:
//  - la velocidad ya no es fija: cambia con la aceleracion que decide el controlador;
//  - un laser en la trasera que da la distancia h y el angulo phi del obstaculo.
//
// Entradas (val):  curvatura (1/m), aceleracion (m/s2)
// Estado (state):  x (m), orientacion (grados), y (m), v (m/s), h (m), phi (grados)
// El coche es un punto y el obstaculo tambien, en (0, 0).

import xfuzzy.PlantModel;

public class Mimodelo1 implements PlantModel {
 private static final double LAPSE = 0.1;   // duracion de un paso de simulacion (s)
 private static final double DT = 0.001;    // paso de integracion (s)
 private static final double P_TAU = 0.5;   // inercia del volante, como en Modelback
 private static final double G_MAX = 0.4;   // curvatura maxima (radio de giro 2,5 m)
 private static final double V_MAX = 1.0;   // velocidad maxima marcha atras (m/s)
 private static final double A_MAX = 2.0;   // aceleracion y frenada maximas (m/s2)
 private static final double V_PARADO = 0.01; // por debajo, al frenar, queda parado
 private static final double H_MAX = 5.0;   // alcance del laser (m)
 private static final double X_OBS = 0.0;   // posicion del obstaculo
 private static final double Y_OBS = 0.0;

 private double x;
 private double y;
 private double orientacion;  // en radianes
 private double v;            // negativa = marcha atras
 private double gamma;

 public Mimodelo1() {
 }

 public void init() {
  x = 8;
  orientacion = 0;
  y = 20;
  v = 0;
  gamma = 0;
 }

 // val = x, orientacion, y, v, h, phi. Los dos ultimos se ignoran: los calcula el laser.
 public void init(double val[]) {
  x = val[0];
  orientacion = val[1]*Math.PI/180;
  y = val[2];
  v = Math.max(-V_MAX, Math.min(0, val[3]));
  gamma = 0;
 }

 public double[] state() {
  double laser[] = laser();
  double state[] = new double[6];
  state[0] = x;
  state[1] = orientacion*180/Math.PI;
  state[2] = y;
  state[3] = v;
  state[4] = laser[0];
  state[5] = laser[1];
  return state;
 }

 // Posicion del obstaculo vista desde la trasera del coche.
 // phi = 0 a la izquierda, 90 justo detras, 180 a la derecha (apartado 4).
 private double[] laser() {
  double dx = X_OBS - x;
  double dy = Y_OBS - y;
  double detras = -dx*Math.sin(orientacion) - dy*Math.cos(orientacion);
  double izquierda = -dx*Math.cos(orientacion) + dy*Math.sin(orientacion);
  double h = Math.sqrt(dx*dx + dy*dy);
  // Fuera de alcance o delante del coche: el laser no ve nada.
  if( h > H_MAX || detras < 0) return new double[] {H_MAX, 90};
  return new double[] {h, Math.atan2(detras, izquierda)*180/Math.PI};
 }

 public double[] compute(double val[]) {
  double gref = val[0];
  double a = Math.max(-A_MAX, Math.min(A_MAX, val[1]));
  double oldgamma = gamma;

  for(double t=0.0; t <= LAPSE; t+=DT) {
    x += v*Math.sin(orientacion)*DT;
    y += v*Math.cos(orientacion)*DT;
    orientacion += v*gamma*DT;
    if( orientacion > Math.PI) orientacion -= 2*Math.PI;
    if( orientacion < -Math.PI) orientacion += 2*Math.PI;
    gamma = gref + (oldgamma-gref)*Math.exp(-t/P_TAU);
    if( gamma > G_MAX) gamma = G_MAX;
    if( gamma < -G_MAX) gamma = -G_MAX;
    v += a*DT;
    if( v < -V_MAX) v = -V_MAX;
    if( v > 0 || (a > 0 && v > -V_PARADO)) v = 0;
  }
  return state();
 }
}
