#include <cstdio>
#include <iostream>
#include <string>
#include <math.h>
using namespace std;
using P=void*;
extern "C" {
P cairo_image_surface_create(int,int,int);
P cairo_image_surface_create_from_png(const char*);
int cairo_image_surface_get_width(P);
unsigned char* cairo_image_surface_get_data(P);
P cairo_create(P); void cairo_destroy(P); void cairo_surface_flush(P);
void cairo_surface_write_to_png(P,const char*);
void cairo_scale(P,double,double);void cairo_translate(P,double,double);
void cairo_set_source_surface(P,P,double,double);
void cairo_paint(P); void cairo_save(P);void cairo_restore(P);
P rsvg_handle_new_from_data(const unsigned char*,size_t,P*);
int rsvg_handle_render_cairo(P,P); void g_object_unref(P);
}
int main(int argc,char** argv){
  if(argc<2)return 1; int w=atoi(argv[1]),h=w*16/9; P surf=cairo_image_surface_create(1,w,h),c=cairo_create(surf),bg[4];
  for(int j=0;j<4;j++) bg[j]=cairo_image_surface_create_from_png(("bg"+to_string(j)+".png").c_str());
  cairo_scale(c,w/540.,w/540.);
  string svg,id;int pic;double z,x,y;
  while(cin>>id>>pic>>z>>x>>y){
    if(pic < 0 || pic >= 4 || cairo_image_surface_get_width(bg[pic]) != 780) return 2;
    getline(cin,svg); cairo_save(c);
    cairo_translate(c,270+x,480+y); cairo_scale(c,z*540/780.,z*540/780.);cairo_set_source_surface(c,bg[pic],-390,-693.5);cairo_paint(c);cairo_restore(c);
    P handle=rsvg_handle_new_from_data((const unsigned char*)svg.data(),svg.size(),nullptr);
    if(!handle || !rsvg_handle_render_cairo(handle,c)) {cerr<<"SVG syntax error at frame "<<id<<endl; return 1;}
    g_object_unref(handle); cairo_surface_flush(surf);
    if(argc>2) cairo_surface_write_to_png(surf,("stills/"+id+".png").c_str());else fwrite(cairo_image_surface_get_data(surf),1,w*h*4,stdout);
  }
}
