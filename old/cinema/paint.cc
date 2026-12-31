// A sharp and a defocused plate share one lens and a continuous focus pull.
#include <cmath>
#include <cstdio>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using P=void*;
extern "C" {
P cairo_image_surface_create(int,int,int);
P cairo_image_surface_create_from_png(const char*);
int cairo_image_surface_get_width(P);
int cairo_image_surface_get_height(P);
unsigned char* cairo_image_surface_get_data(P);
P cairo_create(P); void cairo_destroy(P); void cairo_surface_flush(P);
int cairo_surface_write_to_png(P,const char*);
void cairo_scale(P,double,double);void cairo_translate(P,double,double);
void cairo_set_source_surface(P,P,double,double);
void cairo_paint_with_alpha(P,double); void cairo_save(P);void cairo_restore(P);
P rsvg_handle_new_from_data(const unsigned char*,size_t,P*);
int rsvg_handle_render_cairo(P,P); void g_object_unref(P);
}
int main(int argc,char** argv){
 if(argc<2)return 1;
 int w=atoi(argv[1]),h=w*16/9;
 P surf=cairo_image_surface_create(1,w,h),c=cairo_create(surf);
 vector<P> bg;
 for(int j=0;j<6;j++){
  auto image=cairo_image_surface_create_from_png(("bg"+to_string(j)+".png").c_str());
  if(cairo_image_surface_get_width(image)!=780 || cairo_image_surface_get_height(image)!=1387)break;
  bg.push_back(image);
 }
 cairo_scale(c,w/540.,w/540.);
 string svg,id; int pic,soft; double z,x,y,focus;
 while(cin>>id){
  if(!(cin>>pic>>z>>x>>y>>soft>>focus) || pic<0 || soft<0 || max(pic,soft)>=int(bg.size())
     || focus<0 || focus>1 || !isfinite(z+x+y+focus) || 270*z-abs(x)<270 || 480*z-abs(y)<480)return 2;
  getline(cin,svg); cairo_save(c);
  cairo_translate(c,270+x,480+y); cairo_scale(c,z*540/780.,z*540/780.);
  auto plate=[&](int i,double alpha){
   cairo_set_source_surface(c,bg[i],-390,-693.5);cairo_paint_with_alpha(c,alpha);
  };
  if(focus<1)plate(pic,1);
  if(focus>0)plate(soft,focus);
  cairo_restore(c);
  P handle=rsvg_handle_new_from_data((const unsigned char*)svg.data(),svg.size(),nullptr);
  if(!handle || !rsvg_handle_render_cairo(handle,c)) {cerr<<"SVG syntax error at frame "<<id<<endl; return 1;}
  g_object_unref(handle); cairo_surface_flush(surf);
  if(argc>2){if(cairo_surface_write_to_png(surf,("stills/"+id+".png").c_str()))return 3;}
  else if(fwrite(cairo_image_surface_get_data(surf),1,w*h*4,stdout)!=size_t(w*h*4))return 4;
 }
}
